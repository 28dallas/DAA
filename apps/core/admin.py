from django.contrib import admin
from simple_history.admin import SimpleHistoryAdmin
from .models import SiteSettings


@admin.register(SiteSettings)
class SiteSettingsAdmin(SimpleHistoryAdmin):
    fieldsets = (
        (
            "Organization Identity",
            {
                "fields": ("site_title", "tagline", "email", "phone", "whatsapp_number", "postal_address", "physical_location")
            },
        ),
        (
            "Social Media Profiles",
            {
                "fields": ("facebook_url", "twitter_url", "linkedin_url", "youtube_url")
            },
        ),
        (
            "Homepage Hero Section",
            {
                "fields": ("hero_headline", "hero_subtext", "hero_image")
            },
        ),
        (
            "Donations & Bank Details (Clear placeholders if missing)",
            {
                "fields": (
                    "mpesa_paybill",
                    "mpesa_account_number",
                    "mpesa_till_number",
                    "bank_name",
                    "bank_branch",
                    "bank_account_name",
                    "bank_account_number",
                    "bank_swift_code",
                )
            },
        ),
        (
            "Footer Information",
            {
                "fields": ("footer_text",)
            },
        ),
    )

    def has_add_permission(self, request):
        # Only allow 1 instance
        return not SiteSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False
