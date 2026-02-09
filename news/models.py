from django.db import models
from django.conf import settings
from django.utils.text import slugify

class Category(models.Model):
    name = models.CharField(max_length=120, unique=True)
    slug = models.SlugField(max_length=140, unique=True, blank=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    def save(self, *args, **kwargs):
        if not self.slug: self.slug = slugify(self.name)
        super().save(*args, **kwargs)
    def __str__(self): return self.name

class Tag(models.Model):
    name = models.CharField(max_length=80, unique=True)
    slug = models.SlugField(max_length=100, unique=True, blank=True)
    def save(self, *args, **kwargs):
        if not self.slug: self.slug = slugify(self.name)
        super().save(*args, **kwargs)
    def __str__(self): return self.name

class Country(models.Model):
    name = models.CharField(max_length=120, unique=True)
    code = models.CharField(max_length=3, unique=True)
    slug = models.SlugField(max_length=140, unique=True, blank=True)
    flag = models.CharField(max_length=10, blank=True)
    class Meta: verbose_name_plural = "Countries"; ordering = ['name']
    def save(self, *args, **kwargs):
        if not self.slug: self.slug = slugify(self.name)
        super().save(*args, **kwargs)
    def __str__(self): return f"{self.flag} {self.name}" if self.flag else self.name

class PoliticalParty(models.Model):
    name = models.CharField(max_length=150, unique=True)
    slug = models.SlugField(max_length=180, unique=True, blank=True)
    country = models.ForeignKey(Country, on_delete=models.CASCADE, related_name='parties')
    logo = models.ImageField(upload_to='party_logos/', null=True, blank=True)
    leader = models.CharField(max_length=150, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta: verbose_name_plural = "Political Parties"; ordering = ['name']
    def save(self, *args, **kwargs):
        if not self.slug: self.slug = slugify(self.name)
        super().save(*args, **kwargs)
    def __str__(self): return f"{self.name} ({self.country.code})"

class Article(models.Model):
    STATUS_CHOICES = (('draft', 'Draft'), ('published', 'Published'))
    title = models.CharField(max_length=255)
    slug = models.SlugField(max_length=300, unique=True, blank=True)
    excerpt = models.CharField(max_length=512, blank=True)
    content = models.TextField()
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='articles')
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, related_name='articles')
    country = models.ForeignKey(Country, on_delete=models.SET_NULL, null=True, blank=True, related_name='articles')
    party = models.ForeignKey(PoliticalParty, on_delete=models.SET_NULL, null=True, blank=True, related_name='articles')
    tags = models.ManyToManyField(Tag, blank=True, related_name='articles')
    image = models.ImageField(upload_to='news_images/', null=True, blank=True)
    featured = models.BooleanField(default=False)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    published_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    views = models.IntegerField(default=0)
    def save(self, *args, **kwargs):
        if not self.slug:
            base, i = slugify(self.title)[:240], 1
            slug = base
            while Article.objects.filter(slug=slug).exists():
                slug = f"{base}-{i}"; i += 1
            self.slug = slug
        super().save(*args, **kwargs)
    def __str__(self): return self.title

class Comment(models.Model):
    article = models.ForeignKey(Article, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    name = models.CharField(max_length=150, blank=True)
    email = models.EmailField(blank=True)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    approved = models.BooleanField(default=True)
    class Meta: ordering = ['-created_at']
    def __str__(self): return f"Comment by {self.author or self.name} on {self.article.title}"

class Subscription(models.Model):
    email = models.EmailField(unique=True)
    name = models.CharField(max_length=150, blank=True)
    active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self): return self.email

class SearchHistory(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='search_history')
    query = models.CharField(max_length=512)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta: ordering = ['-created_at']
    def __str__(self): return f"{self.user.username}: {self.query}"

class ContactMessage(models.Model):
    name = models.CharField(max_length=150)
    email = models.EmailField()
    subject = models.CharField(max_length=200)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta: ordering = ['-created_at']
    def __str__(self): return f"Message from {self.name}"

class PublicSubmission(models.Model):
    STATUS_CHOICES = (('pending', 'Pending'), ('approved', 'Approved'), ('rejected', 'Rejected'))
    title = models.CharField(max_length=255)
    excerpt = models.CharField(max_length=512, blank=True)
    content = models.TextField()
    author_name = models.CharField(max_length=150)
    author_email = models.EmailField()
    image = models.ImageField(upload_to='submissions/', null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    approved_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    created_article = models.OneToOneField(Article, on_delete=models.SET_NULL, null=True, blank=True)
    admin_response = models.TextField(blank=True)
    class Meta: ordering = ['-created_at']
    def __str__(self): return f"{self.title} (by {self.author_name})"

class PhotoContest(models.Model):
    STATUS_CHOICES = (('pending', 'Pending'), ('approved', 'Approved'), ('rejected', 'Rejected'))
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    photo = models.ImageField(upload_to='contest_photos/')
    author_name = models.CharField(max_length=150)
    author_email = models.EmailField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    votes = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta: ordering = ['-votes', '-created_at']
    def __str__(self): return f"{self.title} (by {self.author_name})"

class Poll(models.Model):
    question = models.CharField(max_length=255)
    active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    end_date = models.DateTimeField(null=True, blank=True)
    def __str__(self): return self.question

class PollOption(models.Model):
    poll = models.ForeignKey(Poll, on_delete=models.CASCADE, related_name='options')
    text = models.CharField(max_length=255)
    votes = models.IntegerField(default=0)
    def __str__(self): return f"{self.text} ({self.votes})"

class Announcement(models.Model):
    title = models.CharField(max_length=255)
    content = models.TextField(blank=True)
    image = models.ImageField(upload_to='announcements/', null=True, blank=True)
    file = models.FileField(upload_to='announcements/files/', null=True, blank=True)
    active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    class Meta: ordering = ['-created_at']
    def __str__(self): return self.title

class QuestionAnswer(models.Model):
    question = models.CharField(max_length=512)
    answer = models.TextField(blank=True)
    asked_by = models.CharField(max_length=150, blank=True)
    answered_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    is_published = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    answered_at = models.DateTimeField(null=True, blank=True)
    class Meta: ordering = ['-created_at']
    def __str__(self): return self.question

class SiteSettings(models.Model):
    site_name = models.CharField(max_length=100, default="NewsPortal")
    logo = models.ImageField(upload_to='logos/', null=True, blank=True)
    favicon = models.ImageField(upload_to='logos/', null=True, blank=True)
    primary_color = models.CharField(max_length=20, default="#1f2937")
    secondary_color = models.CharField(max_length=20, default="#3b82f6")
    accent_color = models.CharField(max_length=20, default="#f59e0b")
    text_color = models.CharField(max_length=20, default="#374151")
    background_color = models.CharField(max_length=20, default="#ffffff")
    contact_email = models.EmailField(blank=True)
    footer_text = models.TextField(blank=True)
    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)
    @classmethod
    def load(cls):
        obj, created = cls.objects.get_or_create(pk=1)
        return obj
    def __str__(self): return "Site Settings"

class FooterInfo(models.Model):
    col1_title = models.CharField(max_length=100, blank=True)
    col1_content = models.TextField(blank=True)
    col2_title = models.CharField(max_length=100, blank=True)
    col2_links = models.JSONField(default=list, blank=True)
    col3_title = models.CharField(max_length=100, blank=True)
    col3_content = models.TextField(blank=True)
    social_facebook = models.URLField(blank=True)
    social_twitter = models.URLField(blank=True)
    social_instagram = models.URLField(blank=True)
    social_linkedin = models.URLField(blank=True)
    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)
    @classmethod
    def load(cls):
        obj, created = cls.objects.get_or_create(pk=1)
        return obj
    def __str__(self): return "Footer Information"

class TeamMember(models.Model):
    name = models.CharField(max_length=150)
    role = models.CharField(max_length=150)
    bio = models.TextField(blank=True)
    image = models.ImageField(upload_to='team_members/', null=True, blank=True)
    social_linkedin = models.URLField(blank=True)
    social_twitter = models.URLField(blank=True)
    order = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta: ordering = ['order', 'name']
    def __str__(self): return self.name

class BlacklistedWord(models.Model):
    word = models.CharField(max_length=100, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    def save(self, *args, **kwargs):
        self.word = self.word.lower().strip()
        super().save(*args, **kwargs)
    def __str__(self): return self.word

class Advertisement(models.Model):
    POSITION_CHOICES = (('sidebar', 'Sidebar'), ('header', 'Header'), ('footer', 'Footer'))
    title = models.CharField(max_length=150)
    image = models.ImageField(upload_to='ads/')
    link = models.URLField(blank=True)
    position = models.CharField(max_length=20, choices=POSITION_CHOICES, default='sidebar')
    active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self): return self.title

class Donation(models.Model):
    title = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to='donations/')
    active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self): return self.title

class PageHero(models.Model):
    page_name = models.CharField(max_length=50, unique=True)
    title = models.CharField(max_length=200)
    subtitle = models.TextField(blank=True)
    background_color = models.CharField(max_length=20, blank=True)
    title_color = models.CharField(max_length=20, blank=True)
    subtitle_color = models.CharField(max_length=20, blank=True)
    title_font_size = models.CharField(max_length=20, blank=True)
    subtitle_font_size = models.CharField(max_length=20, blank=True)
    def __str__(self): return self.page_name
