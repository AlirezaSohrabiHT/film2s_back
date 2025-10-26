from django.contrib import admin
from .models import Movie, MovieLink, DownloadLink

class MovieLinkInline(admin.TabularInline):
    model = MovieLink
    extra = 1

class DownloadLinkInline(admin.TabularInline):
    model = DownloadLink
    extra = 1
    fields = ['quality', 'label', 'url', 'file_size', 'format', 'sort']

@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = ("title", "year", "download_links_count", "created_at")
    search_fields = ("title", "description", "tags_csv")
    prepopulated_fields = {"slug": ("title",)}
    inlines = [MovieLinkInline, DownloadLinkInline]
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'slug', 'description', 'year', 'poster')
        }),
        ('SEO', {
            'fields': ('seo_title', 'seo_description', 'tags_csv')
        }),
    )
    
    def download_links_count(self, obj):
        return obj.download_links.count()
    download_links_count.short_description = "Download Links"

@admin.register(MovieLink)
class MovieLinkAdmin(admin.ModelAdmin):
    list_display = ("movie", "label", "url", "sort")
    list_filter  = ("movie",)
    search_fields = ("label", "url")

@admin.register(DownloadLink)
class DownloadLinkAdmin(admin.ModelAdmin):
    list_display = ("movie", "quality", "label", "file_size", "url")
    list_filter  = ("movie", "quality")
    search_fields = ("label", "url")