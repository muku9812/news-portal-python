from rest_framework import serializers
from .models import *
from django.contrib.auth import get_user_model

User = get_user_model()

class AuthorSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'last_name']

class CategorySerializer(serializers.ModelSerializer):
    class Meta: model = Category; fields = '__all__'

class TagSerializer(serializers.ModelSerializer):
    class Meta: model = Tag; fields = '__all__'

class CountrySerializer(serializers.ModelSerializer):
    class Meta: model = Country; fields = '__all__'

class PoliticalPartySerializer(serializers.ModelSerializer):
    class Meta: model = PoliticalParty; fields = '__all__'

class ArticleListSerializer(serializers.ModelSerializer):
    author = AuthorSerializer(read_only=True)
    category = CategorySerializer(read_only=True)
    image_url = serializers.SerializerMethodField()

    def get_image_url(self, obj):
        request = self.context.get('request')
        if obj.image and hasattr(obj.image, 'url'):
            return request.build_absolute_uri(obj.image.url)
        return None

    class Meta: 
        model = Article
        fields = ['id', 'title', 'slug', 'excerpt', 'image_url', 'author', 'category', 'featured', 'published_at', 'views']

class ArticleDetailSerializer(ArticleListSerializer):
    tags = TagSerializer(many=True, read_only=True)
    country = CountrySerializer(read_only=True)
    party = PoliticalPartySerializer(read_only=True)
    class Meta(ArticleListSerializer.Meta):
        fields = ArticleListSerializer.Meta.fields + ['content', 'tags', 'country', 'party']

class ArticleCreateUpdateSerializer(serializers.ModelSerializer):
    class Meta: 
        model = Article
        fields = ['title', 'excerpt', 'content', 'category', 'country', 'party', 'tags', 'image', 'featured', 'status']
        extra_kwargs = {
            'image': {'required': False},
            'country': {'required': False, 'allow_null': True},
            'party': {'required': False, 'allow_null': True},
            'tags': {'required': False},
            'category': {'required': True},
            'title': {'required': True},
            'content': {'required': True},
        }

class CommentSerializer(serializers.ModelSerializer):
    author = AuthorSerializer(read_only=True)
    class Meta: model = Comment; fields = '__all__'

class SubscriptionSerializer(serializers.ModelSerializer):
    class Meta: model = Subscription; fields = '__all__'

class SearchHistorySerializer(serializers.ModelSerializer):
    class Meta: model = SearchHistory; fields = '__all__'

class ContactMessageSerializer(serializers.ModelSerializer):
    class Meta: model = ContactMessage; fields = '__all__'

class PublicSubmissionSerializer(serializers.ModelSerializer):
    class Meta: model = PublicSubmission; fields = '__all__'

class PhotoContestSerializer(serializers.ModelSerializer):
    class Meta: model = PhotoContest; fields = '__all__'

class PollOptionSerializer(serializers.ModelSerializer):
    class Meta: model = PollOption; fields = ['id', 'text', 'votes']

class PollSerializer(serializers.ModelSerializer):
    options = PollOptionSerializer(many=True, read_only=True)
    class Meta: model = Poll; fields = '__all__'

class AnnouncementSerializer(serializers.ModelSerializer):
    class Meta: model = Announcement; fields = '__all__'

class QuestionAnswerSerializer(serializers.ModelSerializer):
    class Meta: model = QuestionAnswer; fields = '__all__'

class SiteSettingsSerializer(serializers.ModelSerializer):
    logo_url = serializers.SerializerMethodField()
    favicon_url = serializers.SerializerMethodField()

    class Meta:
        model = SiteSettings
        fields = '__all__'
        read_only_fields = ['logo_url', 'favicon_url']

    def get_logo_url(self, obj):
        request = self.context.get('request')
        if obj.logo and hasattr(obj.logo, 'url'):
            return request.build_absolute_uri(obj.logo.url)
        return None

    def get_favicon_url(self, obj):
        request = self.context.get('request')
        if obj.favicon and hasattr(obj.favicon, 'url'):
            return request.build_absolute_uri(obj.favicon.url)
        return None

class FooterInfoSerializer(serializers.ModelSerializer):
    class Meta: model = FooterInfo; fields = '__all__'

class TeamMemberSerializer(serializers.ModelSerializer):
    class Meta: model = TeamMember; fields = '__all__'

class BlacklistedWordSerializer(serializers.ModelSerializer):
    class Meta: model = BlacklistedWord; fields = '__all__'

class AdvertisementSerializer(serializers.ModelSerializer):
    class Meta: model = Advertisement; fields = '__all__'

class DonationSerializer(serializers.ModelSerializer):
    class Meta: model = Donation; fields = '__all__'

class PageHeroSerializer(serializers.ModelSerializer):
    class Meta: model = PageHero; fields = '__all__'
