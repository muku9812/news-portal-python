from django.db import models

class SiteSettings(models.Model):
    """Global site settings"""
    site_name = models.CharField(max_length=255, default='NewsPortal')
    site_tagline = models.CharField(max_length=255, blank=True, default='Your trusted news source')
    logo = models.ImageField(upload_to='logo/', null=True, blank=True)
    favicon = models.ImageField(upload_to='favicon/', null=True, blank=True)
    primary_color = models.CharField(max_length=7, default='#3b82f6')
    accent_color = models.CharField(max_length=7, default='#f59e0b')
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    footer_text = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Site Settings"
        verbose_name_plural = "Site Settings"

    def __str__(self):
        return self.site_name


class Announcement(models.Model):
    """Announcements/Banners for the website"""
    STATUS_CHOICES = (
        ('active', 'Active'),
        ('inactive', 'Inactive'),
    )

    title = models.CharField(max_length=255)
    message = models.TextField()
    background_color = models.CharField(max_length=7, default='#fbbf24')
    text_color = models.CharField(max_length=7, default='#1f2937')
    icon = models.CharField(max_length=50, blank=True, default='📢')  # emoji
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    priority = models.IntegerField(default=0)  # Higher number = higher priority
    start_date = models.DateTimeField(null=True, blank=True)
    end_date = models.DateTimeField(null=True, blank=True)
    action_url = models.URLField(blank=True)  # Optional link
    action_text = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-priority', '-created_at']
        verbose_name_plural = "Announcements"

    def __str__(self):
        return self.title

    def is_active_now(self):
        from django.utils import timezone
        now = timezone.now()
        if self.status != 'active':
            return False
        if self.start_date and now < self.start_date:
            return False
        if self.end_date and now > self.end_date:
            return False
        return True

