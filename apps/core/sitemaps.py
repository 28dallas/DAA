from django.contrib.sitemaps import Sitemap
from django.urls import reverse
from content.models import Programme, NewsPost


class StaticViewSitemap(Sitemap):
    priority = 0.8
    changefreq = "weekly"

    def items(self):
        return [
            "home",
            "about",
            "programs_index",
            "governance",
            "get_involved",
            "contact",
            "stories_list",
            "events_list",
            "gallery_list",
            "resources_list",
            "volunteer",
            "donate",
            "faq",
            "privacy_policy",
            "terms",
            "safeguarding_policy",
        ]

    def location(self, item):
        return reverse(item)


class ProgrammeSitemap(Sitemap):
    changefreq = "monthly"
    priority = 0.9

    def items(self):
        return Programme.objects.filter(published=True)


class NewsPostSitemap(Sitemap):
    changefreq = "weekly"
    priority = 0.7

    def items(self):
        return NewsPost.objects.filter(status="published")

    def lastmod(self, obj):
        return obj.publish_date
