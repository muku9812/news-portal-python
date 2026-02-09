from rest_framework import viewsets, permissions, filters, status, views
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from .models import *
from .serializers import *
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import IsAuthenticatedOrReadOnly, IsAdminUser, IsAuthenticated
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.db.models import Count, Sum, Q, F
from django.db.models.functions import TruncDay
from datetime import timedelta

class StandardResultsSetPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = 'page_size'

class ArticleViewSet(viewsets.ModelViewSet):
    queryset = Article.objects.all().order_by('-published_at')
    permission_classes = [IsAuthenticatedOrReadOnly]
    lookup_field = 'slug'
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['category__slug', 'country__slug', 'tags__slug']
    search_fields = ['title', 'content', 'excerpt']
    ordering_fields = ['published_at', 'views']
    pagination_class = StandardResultsSetPagination
    
    def get_serializer_class(self):
        if self.action == 'list': return ArticleListSerializer
        if self.action == 'retrieve': return ArticleDetailSerializer
        return ArticleCreateUpdateSerializer
    
    def get_serializer_context(self):
        return {'request': self.request}

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object(); instance.views = F('views') + 1; instance.save(update_fields=['views']); instance.refresh_from_db()
        return Response(self.get_serializer(instance).data)

    @action(detail=True, methods=['get'])
    def related(self, request, *args, **kwargs):
        article = self.get_object()
        related_articles = Article.objects.filter(category=article.category, status='published').exclude(pk=article.pk).order_by('-published_at')[:3]
        return Response(ArticleListSerializer(related_articles, many=True, context=self.get_serializer_context()).data)

    @action(detail=True, methods=['post'], permission_classes=[IsAdminUser])
    def set_status(self, request, *args, **kwargs):
        article = self.get_object()
        new_status = request.data.get('status')
        if new_status not in ['draft', 'published']:
            return Response({'error': 'Invalid status'}, status=status.HTTP_400_BAD_REQUEST)
        article.status = new_status
        article.save()
        return Response(ArticleListSerializer(article, context={'request': request}).data)

class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all().order_by('name')
    serializer_class = CategorySerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

class TagViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Tag.objects.all().order_by('name')
    serializer_class = TagSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

class CountryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Country.objects.all().order_by('name')
    serializer_class = CountrySerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

class PoliticalPartyViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = PoliticalParty.objects.all().order_by('name')
    serializer_class = PoliticalPartySerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

class CommentViewSet(viewsets.ModelViewSet):
    queryset = Comment.objects.all().order_by('-created_at')
    serializer_class = CommentSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['article', 'approved']
    pagination_class = StandardResultsSetPagination

    def get_queryset(self):
        qs = super().get_queryset()
        if not self.request.user.is_staff:
            qs = qs.filter(approved=True)
        return qs.order_by('-created_at')

    def perform_create(self, serializer):
        content = serializer.validated_data.get('content', '').lower()
        blacklisted = BlacklistedWord.objects.values_list('word', flat=True)
        is_approved = True
        for word in blacklisted:
            if word in content:
                is_approved = False
                break
        serializer.save(author=self.request.user if self.request.user.is_authenticated else None, approved=is_approved)

    @action(detail=True, methods=['post'], permission_classes=[IsAdminUser])
    def approve(self, request, pk=None):
        comment = self.get_object()
        comment.approved = True
        comment.save()
        return Response({'status': 'approved'})

    @action(detail=True, methods=['post'], permission_classes=[IsAdminUser])
    def reject(self, request, pk=None):
        comment = self.get_object()
        comment.approved = False
        comment.save()
        return Response({'status': 'rejected'})

class SubscriptionViewSet(viewsets.ModelViewSet):
    queryset = Subscription.objects.all()
    serializer_class = SubscriptionSerializer
    permission_classes = [permissions.AllowAny]

class PublicSubmissionViewSet(viewsets.ModelViewSet):
    queryset = PublicSubmission.objects.all()
    serializer_class = PublicSubmissionSerializer
    permission_classes = [permissions.AllowAny]
    
    @action(detail=True, methods=['post'], permission_classes=[IsAdminUser])
    def approve(self, request, pk=None):
        submission = self.get_object()
        article = Article.objects.create(title=submission.title, content=submission.content, author=request.user, status='published')
        submission.status = 'approved'; submission.created_article = article; submission.save()
        return Response({'status': 'approved'})

    @action(detail=True, methods=['post'], permission_classes=[IsAdminUser])
    def reject(self, request, pk=None):
        submission = self.get_object()
        submission.status = 'rejected'
        submission.admin_response = request.data.get('response', '')
        submission.save()
        return Response({'status': 'rejected'})

class PollViewSet(viewsets.ModelViewSet):
    queryset = Poll.objects.all().order_by('-created_at')
    serializer_class = PollSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        if self.request.user.is_anonymous:
            return Poll.objects.filter(active=True).order_by('-created_at')
        return Poll.objects.all().order_by('-created_at')

    @action(detail=True, methods=['post'])
    def vote(self, request, pk=None):
        option = get_object_or_404(PollOption, pk=request.data.get('option_id'), poll_id=pk)
        option.votes = F('votes') + 1; option.save(); option.refresh_from_db()
        return Response({'votes': option.votes})
    
    @action(detail=True, methods=['post'], permission_classes=[IsAdminUser])
    def add_option(self, request, pk=None):
        poll = self.get_object()
        PollOption.objects.create(poll=poll, text=request.data.get('text'))
        return Response({'status': 'option added'})

class SiteSettingsView(views.APIView):
    permission_classes = [IsAuthenticatedOrReadOnly]
    def get(self, request): return Response(SiteSettingsSerializer(SiteSettings.load(), context={'request': request}).data)
    def post(self, request):
        if not request.user.is_staff: return Response(status=status.HTTP_403_FORBIDDEN)
        serializer = SiteSettingsSerializer(SiteSettings.load(), data=request.data, context={'request': request})
        if serializer.is_valid(): serializer.save(); return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    def delete(self, request):
        if not request.user.is_staff: return Response(status=status.HTTP_403_FORBIDDEN)
        settings = SiteSettings.load()
        if request.query_params.get('field') == 'logo': settings.logo.delete()
        elif request.query_params.get('field') == 'favicon': settings.favicon.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

class AnalyticsView(views.APIView):
    permission_classes = [IsAdminUser]
    def get(self, request):
        last_30_days = timezone.now() - timedelta(days=30)
        articles_over_time = Article.objects.filter(created_at__gte=last_30_days).annotate(day=TruncDay('created_at')).values('day').annotate(count=Count('id')).order_by('day')
        subscribers_over_time = Subscription.objects.filter(created_at__gte=last_30_days).annotate(day=TruncDay('created_at')).values('day').annotate(count=Count('id')).order_by('day')
        comment_status = list(Comment.objects.values('approved').annotate(count=Count('id')))

        return Response({
            'summary': {
                'articles': Article.objects.count(),
                'total_views': Article.objects.aggregate(total=Sum('views'))['total'] or 0,
                'subscribers': Subscription.objects.count(),
                'comments': Comment.objects.count(),
            },
            'top_categories': list(Category.objects.annotate(count=Count('articles')).values('name', 'count').order_by('-count')[:5]),
            'articles_over_time': list(articles_over_time),
            'subscribers_over_time': list(subscribers_over_time),
            'comment_status': comment_status,
        })

class ContactMessageViewSet(viewsets.ModelViewSet):
    queryset = ContactMessage.objects.all()
    serializer_class = ContactMessageSerializer
    def get_permissions(self):
        if self.action == 'create': return [permissions.AllowAny()]
        return [IsAdminUser()]

class SearchHistoryViewSet(viewsets.ModelViewSet):
    queryset = SearchHistory.objects.all()
    serializer_class = SearchHistorySerializer
    permission_classes = [IsAuthenticated]

class PhotoContestViewSet(viewsets.ModelViewSet):
    queryset = PhotoContest.objects.all()
    serializer_class = PhotoContestSerializer
    permission_classes = [permissions.AllowAny]

    @action(detail=True, methods=['post'], permission_classes=[IsAdminUser])
    def approve(self, request, pk=None):
        photo = self.get_object()
        photo.status = 'approved'
        photo.save()
        return Response({'status': 'approved'})

    @action(detail=True, methods=['post'], permission_classes=[IsAdminUser])
    def reject(self, request, pk=None):
        photo = self.get_object()
        photo.status = 'rejected'
        photo.save()
        return Response({'status': 'rejected'})

class AnnouncementViewSet(viewsets.ModelViewSet):
    queryset = Announcement.objects.all()
    serializer_class = AnnouncementSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    
    @action(detail=True, methods=['post'], permission_classes=[IsAdminUser])
    def unlink_file(self, request, pk=None):
        announcement = self.get_object()
        field = request.data.get('field')
        if field == 'image': announcement.image.delete()
        elif field == 'file': announcement.file.delete()
        announcement.save()
        return Response({'status': 'file unlinked'})

class QuestionAnswerViewSet(viewsets.ModelViewSet):
    queryset = QuestionAnswer.objects.all()
    serializer_class = QuestionAnswerSerializer
    permission_classes = [permissions.AllowAny]

class FooterInfoView(views.APIView):
    permission_classes = [IsAuthenticatedOrReadOnly]
    def get(self, request): return Response(FooterInfoSerializer(FooterInfo.load()).data)
    def post(self, request):
        if not request.user.is_staff: return Response(status=status.HTTP_403_FORBIDDEN)
        serializer = FooterInfoSerializer(FooterInfo.load(), data=request.data)
        if serializer.is_valid(): serializer.save(); return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class TeamMemberViewSet(viewsets.ModelViewSet):
    queryset = TeamMember.objects.all()
    serializer_class = TeamMemberSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

class BlacklistedWordViewSet(viewsets.ModelViewSet):
    queryset = BlacklistedWord.objects.all()
    serializer_class = BlacklistedWordSerializer
    permission_classes = [IsAdminUser]

class AdvertisementViewSet(viewsets.ModelViewSet):
    queryset = Advertisement.objects.all()
    serializer_class = AdvertisementSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        if not self.request.user.is_staff:
            return Advertisement.objects.filter(active=True)
        return Advertisement.objects.all()

class DonationViewSet(viewsets.ModelViewSet):
    queryset = Donation.objects.all()
    serializer_class = DonationSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        if not self.request.user.is_staff:
            return Donation.objects.filter(active=True)
        return Donation.objects.all()

class PageHeroViewSet(viewsets.ModelViewSet):
    queryset = PageHero.objects.all()
    serializer_class = PageHeroSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    lookup_field = 'page_name'
