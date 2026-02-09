from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    ArticleViewSet, CategoryViewSet, TagViewSet, CountryViewSet, CommentViewSet,
    SubscriptionViewSet, PublicSubmissionViewSet, PollViewSet, SiteSettingsView,
    AnalyticsView, ContactMessageViewSet, SearchHistoryViewSet, PhotoContestViewSet,
    AnnouncementViewSet, QuestionAnswerViewSet, PoliticalPartyViewSet,
    FooterInfoView, TeamMemberViewSet, BlacklistedWordViewSet, AdvertisementViewSet, 
    DonationViewSet, PageHeroViewSet
)

router = DefaultRouter()
router.register('articles', ArticleViewSet, basename='article')
router.register('categories', CategoryViewSet, basename='category')
router.register('tags', TagViewSet, basename='tag')
router.register('countries', CountryViewSet, basename='country')
router.register('comments', CommentViewSet, basename='comment')
router.register('subscriptions', SubscriptionViewSet, basename='subscription')
router.register('search-history', SearchHistoryViewSet, basename='searchhistory')
router.register('submissions', PublicSubmissionViewSet, basename='submission')
router.register('photo-contest', PhotoContestViewSet, basename='photocontest')
router.register('polls', PollViewSet, basename='poll')
router.register('parties', PoliticalPartyViewSet, basename='party')
router.register('announcements', AnnouncementViewSet, basename='announcement')
router.register('qa', QuestionAnswerViewSet, basename='qa')
router.register('contact', ContactMessageViewSet, basename='contact')
router.register('team-members', TeamMemberViewSet, basename='teammember')
router.register('blacklisted-words', BlacklistedWordViewSet, basename='blacklistedword')
router.register('advertisements', AdvertisementViewSet, basename='advertisement')
router.register('donations', DonationViewSet, basename='donation')
router.register('page-heros', PageHeroViewSet, basename='pagehero')

urlpatterns = [
    path('', include(router.urls)),
    path('settings/', SiteSettingsView.as_view(), name='site-settings'),
    path('analytics/', AnalyticsView.as_view(), name='analytics'),
    path('footer-info/', FooterInfoView.as_view(), name='footer-info'),
]
