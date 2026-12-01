from django.contrib import admin
from simple_history.admin import SimpleHistoryAdmin
from .models import ContactInquiry, PartnershipInquiry, VolunteerApplication, NewsletterSubscriber


@admin.register(ContactInquiry)
class ContactInquiryAdmin(SimpleHistoryAdmin):
    list_display = ("subject", "name", "email", "is_handled", "created_at")
    list_filter = ("is_handled", "created_at")
    list_editable = ("is_handled",)
    search_fields = ("name", "email", "subject", "message")


@admin.register(PartnershipInquiry)
class PartnershipInquiryAdmin(SimpleHistoryAdmin):
    list_display = ("organisation", "contact", "email", "is_handled", "created_at")
    list_filter = ("is_handled", "created_at")
    list_editable = ("is_handled",)
    search_fields = ("organisation", "contact", "email", "message")


@admin.register(VolunteerApplication)
class VolunteerApplicationAdmin(SimpleHistoryAdmin):
    list_display = ("full_name", "phone", "email", "sub_county", "skills", "is_handled", "created_at")
    list_filter = ("sub_county", "is_handled", "created_at")
    list_editable = ("is_handled",)
    search_fields = ("full_name", "email", "skills", "areas_of_interest")


@admin.register(NewsletterSubscriber)
class NewsletterSubscriberAdmin(admin.ModelAdmin):
    list_display = ("email", "is_verified", "consent_given", "subscribed_at")
    list_filter = ("is_verified", "consent_given", "subscribed_at")
    search_fields = ("email",)
