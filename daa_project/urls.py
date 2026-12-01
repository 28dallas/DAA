"""
URL Configuration for Dreams Alive Africa (DAA)
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import TemplateView
from django.contrib.sitemaps.views import sitemap
from core.sitemaps import StaticViewSitemap, ProgrammeSitemap, NewsPostSitemap

sitemaps = {
    "static": StaticViewSitemap,
    "programmes": ProgrammeSitemap,
    "news": NewsPostSitemap,
}

# Admin branding
admin.site.site_header = "Dreams Alive Africa Administration"
admin.site.site_title = "DAA Management Portal"
admin.site.index_title = "Welcome to Dreams Alive Africa CBO Management"

urlpatterns = [
    # Custom Admin Path
    path(settings.ADMIN_URL_PATH, admin.site.urls),
    path("index.html", TemplateView.as_view(template_name="index.html")),
    path("about.html", TemplateView.as_view(template_name="about.html")),
    path("programs.html", TemplateView.as_view(template_name="programs.html")),
    path("governance.html", TemplateView.as_view(template_name="governance.html")),
    path("get-involved.html", TemplateView.as_view(template_name="get-involved.html")),
    path("contact.html", TemplateView.as_view(template_name="contact.html")),
    # API endpoints
    path("api/", include("api.urls")),
    # SEO: Robots and Sitemaps
    path(
        "robots.txt",
        TemplateView.as_view(template_name="robots.txt", content_type="text/plain"),
    ),
    path(
        "sitemap.xml",
        sitemap,
        {"sitemaps": sitemaps},
        name="django.contrib.sitemaps.views.sitemap",
    ),
    # Public views
    path("", include("core.urls")),
    path("programs/", include("content.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.BASE_DIR / "assets")
    urlpatterns += static("/assets/", document_root=settings.BASE_DIR / "assets")
