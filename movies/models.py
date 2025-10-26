import uuid
from django.db import models
from django.utils.text import slugify

class Movie(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    # Core
    title = models.CharField(max_length=200, unique=True)
    slug  = models.SlugField(max_length=220, unique=True, blank=True)
    description = models.TextField(blank=True)

    # Poster image (local file)
    poster = models.ImageField(upload_to="posters/", blank=True, null=True)

    # SEO
    seo_title       = models.CharField(max_length=70, blank=True, help_text="HTML <title> (<= 60-70 chars)")
    seo_description = models.CharField(max_length=160, blank=True, help_text="Meta description (<= 160 chars)")
    tags_csv        = models.CharField(max_length=300, blank=True, help_text="Comma-separated tags, e.g. action,drama")

    # Optional extras
    year = models.PositiveIntegerField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def tags_list(self):
        return [t.strip() for t in self.tags_csv.split(",") if t.strip()]
    
    def get_download_links(self):
        """Get download links grouped by quality"""
        return self.download_links.all().order_by('quality', 'label')

    def __str__(self):
        return self.title


class MovieLink(models.Model):
    """
    Flexible related links: e.g. 'Official site', 'Trailer', 'Buy', 'Watch', etc.
    """
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name="links")
    label = models.CharField(max_length=100)             # e.g. "Trailer", "Watch"
    url   = models.URLField(max_length=500)
    sort  = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["sort", "label"]

    def __str__(self):
        return f"{self.movie.title} — {self.label}"


class DownloadLink(models.Model):
    """
    Download links for different qualities
    """
    QUALITY_CHOICES = [
        ('480p', '480p'),
        ('720p', '720p'),
        ('1080p', '1080p'),
        ('4K', '4K Ultra HD'),
    ]
    
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name="download_links")
    quality = models.CharField(max_length=10, choices=QUALITY_CHOICES)
    label = models.CharField(max_length=100, help_text="e.g. 'Download 1080p', 'HD Version'")
    url = models.URLField(max_length=500, help_text="Direct download link")
    file_size = models.CharField(max_length=20, blank=True, help_text="e.g. '1.5 GB', '750 MB'")
    format = models.CharField(max_length=10, blank=True, help_text="e.g. 'MP4', 'MKV', 'AVI'")
    sort = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["sort", "quality"]
        unique_together = ['movie', 'quality']

    def __str__(self):
        return f"{self.movie.title} — {self.quality} ({self.file_size})"