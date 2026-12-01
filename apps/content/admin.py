from django.contrib import admin
from simple_history.admin import SimpleHistoryAdmin
from .models import (
    Programme,
    NewsPost,
    Event,
    GalleryAlbum,
    GalleryImage,
    TeamMember,
    Partner,
    Document,
    ImpactFigure,
    Testimonial,
)


@admin.register(Programme)
class ProgrammeAdmin(SimpleHistoryAdmin):
    list_display = ("title", "sdg_tags", "order", "published")
    list_editable = ("order", "published")
    prepopulated_fields = {"slug": ("title",)}
    search_fields = ("title", "summary")


@admin.register(NewsPost)
class NewsPostAdmin(SimpleHistoryAdmin):
    list_display = ("title", "category", "author", "publish_date", "status", "photo_consent_confirmed")
    list_filter = ("status", "category", "photo_consent_confirmed", "publish_date")
    list_editable = ("status",)
    prepopulated_fields = {"slug": ("title",)}
    search_fields = ("title", "excerpt", "body")
    fieldsets = (
        (None, {"fields": ("title", "slug", "category", "author", "status")}),
        ("Content", {"fields": ("excerpt", "body")}),
        ("Media & Safeguarding", {"fields": ("cover_image", "photo_consent_confirmed")}),
    )


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ("title", "date_time", "location", "published")
    list_filter = ("published", "date_time")
    prepopulated_fields = {"slug": ("title",)}
    search_fields = ("title", "location", "description")


class GalleryImageInline(admin.TabularInline):
    model = GalleryImage
    extra = 1
    fields = ("image", "caption", "alt_text", "photo_consent_confirmed", "order")


@admin.register(GalleryAlbum)
class GalleryAlbumAdmin(admin.ModelAdmin):
    list_display = ("title", "created_at")
    prepopulated_fields = {"slug": ("title",)}
    inlines = [GalleryImageInline]


@admin.register(GalleryImage)
class GalleryImageAdmin(admin.ModelAdmin):
    list_display = ("caption", "album", "photo_consent_confirmed", "order")
    list_filter = ("album", "photo_consent_confirmed")
    search_fields = ("caption", "alt_text")


@admin.register(TeamMember)
class TeamMemberAdmin(admin.ModelAdmin):
    list_display = ("name", "role", "category", "term_start", "term_end", "order")
    list_filter = ("category", "role")
    list_editable = ("order",)
    search_fields = ("name", "short_bio")


@admin.register(Partner)
class PartnerAdmin(admin.ModelAdmin):
    list_display = ("name", "url", "order")
    list_editable = ("order",)
    search_fields = ("name",)


@admin.register(Document)
class DocumentAdmin(SimpleHistoryAdmin):
    list_display = ("title", "category", "year", "public", "uploaded_at")
    list_filter = ("category", "year", "public")
    list_editable = ("public",)
    search_fields = ("title",)


@admin.register(ImpactFigure)
class ImpactFigureAdmin(admin.ModelAdmin):
    list_display = ("label", "value", "source_note", "as_of_date", "published", "order")
    list_filter = ("published",)
    list_editable = ("published", "order")
    search_fields = ("label", "source_note")


@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    list_display = ("name", "role", "consent_given", "order")
    list_filter = ("consent_given",)
    list_editable = ("consent_given", "order")
    search_fields = ("name", "quote")
