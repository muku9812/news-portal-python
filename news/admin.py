from django.contrib import admin
from .models import (
    Article, Category, Tag, Country, Comment, PublicSubmission, PhotoContest, 
    Poll, PollOption, Announcement, QuestionAnswer, SiteSettings, ContactMessage, 
    PoliticalParty, Subscription, SearchHistory, FooterInfo, TeamMember, BlacklistedWord,
    Advertisement, Donation, PageHero
)

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'created_at')
    prepopulated_fields = {'slug': ('name',)}

@admin.register(Country)
class CountryAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'flag')
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ('name', 'code')

@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}

@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'category', 'status', 'featured', 'published_at')
    search_fields = ('title', 'excerpt', 'content')
    list_filter = ('status', 'featured', 'category', 'country')
    prepopulated_fields = {'slug': ('title',)}
    date_hierarchy = 'published_at'

@admin.register(PublicSubmission)
class PublicSubmissionAdmin(admin.ModelAdmin):
    list_display = ('title', 'author_name', 'status', 'created_at')
    search_fields = ('title', 'author_name', 'author_email')
    list_filter = ('status', 'created_at')
    readonly_fields = ('created_at', 'approved_by', 'created_article')

@admin.register(PhotoContest)
class PhotoContestAdmin(admin.ModelAdmin):
    list_display = ('title', 'author_name', 'status', 'votes', 'created_at')
    search_fields = ('title', 'author_name', 'author_email')
    list_filter = ('status', 'created_at')
    readonly_fields = ('votes', 'created_at')

@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('article', 'author', 'name', 'created_at', 'approved')
    list_filter = ('approved', 'created_at')
    search_fields = ('content', 'name', 'email')

@admin.register(Poll)
class PollAdmin(admin.ModelAdmin):
    list_display = ('question', 'active', 'created_at', 'end_date')

@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    list_display = ('title', 'active', 'created_at', 'expires_at')

@admin.register(QuestionAnswer)
class QuestionAnswerAdmin(admin.ModelAdmin):
    list_display = ('question', 'is_published', 'answered_by', 'created_at')

@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'subject', 'created_at')
    readonly_fields = ('name', 'email', 'subject', 'message', 'created_at')

@admin.register(TeamMember)
class TeamMemberAdmin(admin.ModelAdmin):
    list_display = ('name', 'role', 'order')

@admin.register(BlacklistedWord)
class BlacklistedWordAdmin(admin.ModelAdmin):
    list_display = ('word', 'created_at')
    search_fields = ('word',)

@admin.register(Advertisement)
class AdvertisementAdmin(admin.ModelAdmin):
    list_display = ('title', 'position', 'active', 'created_at')
    list_filter = ('position', 'active')

@admin.register(Donation)
class DonationAdmin(admin.ModelAdmin):
    list_display = ('title', 'active', 'created_at')
    list_filter = ('active',)

@admin.register(PageHero)
class PageHeroAdmin(admin.ModelAdmin):
    list_display = ('page_name', 'title')

# Register remaining models
admin.site.register(PoliticalParty)
admin.site.register(SiteSettings)
admin.site.register(PollOption)
admin.site.register(SearchHistory)
admin.site.register(Subscription)
admin.site.register(FooterInfo)
