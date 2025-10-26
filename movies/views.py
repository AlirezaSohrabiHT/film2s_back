from django.shortcuts import render, get_object_or_404
from django.http import HttpRequest
from .models import Movie

def movie_list(request: HttpRequest):
    movies = Movie.objects.all()
    return render(request, "movies/movie_list.html", {"movies": movies})

def movie_detail(request: HttpRequest, slug: str):
    m = get_object_or_404(Movie, slug=slug)
    
    # Organize download links by quality
    download_links = {}
    for link in m.download_links.all():
        if link.quality not in download_links:
            download_links[link.quality] = []
        download_links[link.quality].append(link)
    
    # Build SEO context
    page_title = m.seo_title or m.title
    meta_desc = m.seo_description or (m.description[:157] + "…") if m.description else ""
    
    return render(request, "movies/movie_detail.html", {
        "m": m,
        "download_links": download_links,
        "page_title": page_title,
        "meta_desc": meta_desc,
        "canonical_url": request.build_absolute_uri(),
    })