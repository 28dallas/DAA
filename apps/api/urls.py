from django.urls import path
from . import views

urlpatterns = [
    path("membership/", views.MembershipApplicationAPIView.as_view(), name="api_membership"),
    path("partnership/", views.PartnershipInquiryAPIView.as_view(), name="api_partnership"),
    path("contact/", views.ContactInquiryAPIView.as_view(), name="api_contact"),
    path("volunteer/", views.VolunteerApplicationAPIView.as_view(), name="api_volunteer"),
    path("newsletter/", views.NewsletterSubscribeAPIView.as_view(), name="api_newsletter"),
    path("donate/mpesa/", views.MpesaDonationAPIView.as_view(), name="api_donate_mpesa"),
    path("mpesa/callback/", views.MpesaCallbackAPIView.as_view(), name="api_mpesa_callback"),
]
