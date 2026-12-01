from django.shortcuts import render, get_object_or_404
from .models import Programme, NewsPost


def programme_detail_view(request, slug):
    programme = get_object_or_404(Programme, slug=slug, published=True)
    # Related stories or updates
    related_stories = NewsPost.objects.filter(status="published")[:3]
    return render(
        request,
        "content/programme_detail.html",
        {
            "programme": programme,
            "related_stories": related_stories,
        },
    )
