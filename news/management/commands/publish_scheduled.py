from django.core.management.base import BaseCommand
from django.utils import timezone
from news.models import Article


class Command(BaseCommand):
    help = 'Publish scheduled articles whose published_at <= now and status is draft'

    def handle(self, *args, **options):
        now = timezone.now()
        qs = Article.objects.filter(status='draft', published_at__isnull=False, published_at__lte=now)
        count = qs.update(status='published')
        self.stdout.write(self.style.SUCCESS(f'Published {count} articles'))

