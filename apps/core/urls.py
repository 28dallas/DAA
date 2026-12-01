from django.urls import path
from . import views

urlpatterns = [
    path("", views.home_view, name="home"),
    path("about/", views.about_view, name="about"),
    path("programs/", views.programs_view, name="programs_index"),
    path("governance/", views.governance_view, name="governance"),
    path("get-involved/", views.get_involved_view, name="get_involved"),
    path("contact/", views.contact_view, name="contact"),
    # New required pages
    path("stories/", views.stories_view, name="stories_list"),
    path("stories/<slug:slug>/", views.story_detail_view, name="news_detail"),
    path("events/", views.events_view, name="events_list"),
    path("gallery/", views.gallery_view, name="gallery_list"),
    path("resources/", views.resources_view, name="resources_list"),
    path("volunteer/", views.volunteer_view, name="volunteer"),
    path("donate/", views.donate_view, name="donate"),
    path("faq/", views.faq_view, name="faq"),
    path("privacy-policy/", views.privacy_policy_view, name="privacy_policy"),
    path("terms/", views.terms_view, name="terms"),
    path("safeguarding-policy/", views.safeguarding_policy_view, name="safeguarding_policy"),
    path("thank-you/", views.thank_you_view, name="thank_you"),
    # Language switcher
    path("set-language/<str:lang_code>/", views.set_language_view, name="set_language"),
]
