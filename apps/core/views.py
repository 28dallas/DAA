from django.shortcuts import render, get_object_or_404, redirect
from django.utils import timezone
from django.utils import translation
from content.models import (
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
from governance.models import Meeting
from core.models import SiteSettings


def home_view(request):
    programmes = Programme.objects.filter(published=True)
    latest_stories = NewsPost.objects.filter(status="published")[:3]
    upcoming_events = Event.objects.filter(published=True, date_time__gte=timezone.now())[:3]
    # Sourced impact figures - only shown if published figures exist
    impact_figures = ImpactFigure.objects.filter(published=True)
    # Testimonials with confirmed consent only
    testimonials = Testimonial.objects.filter(consent_given=True)
    # Recent gallery images with verified consent
    gallery_images = GalleryImage.objects.filter(photo_consent_confirmed=True)[:6]
    partners = Partner.objects.all()

    return render(
        request,
        "index.html",
        {
            "programmes": programmes,
            "latest_stories": latest_stories,
            "upcoming_events": upcoming_events,
            "impact_figures": impact_figures,
            "testimonials": testimonials,
            "gallery_images": gallery_images,
            "partners": partners,
        },
    )


def about_view(request):
    team_members = TeamMember.objects.all()
    partners = Partner.objects.all()
    return render(
        request,
        "about.html",
        {
            "team_members": team_members,
            "partners": partners,
        },
    )


def programs_view(request):
    programmes = Programme.objects.filter(published=True)
    return render(
        request,
        "programs.html",
        {
            "programmes": programmes,
        },
    )


def governance_view(request):
    board_members = TeamMember.objects.filter(category="board")
    management = TeamMember.objects.filter(category="management")
    constitution_doc = Document.objects.filter(category="constitution", public=True).first()
    audited_reports = Document.objects.filter(category="audited_accounts", public=True)
    annual_reports = Document.objects.filter(category="annual_report", public=True)
    meetings = Meeting.objects.filter(is_public=True)

    return render(
        request,
        "governance.html",
        {
            "board_members": board_members,
            "management": management,
            "constitution_doc": constitution_doc,
            "audited_reports": audited_reports,
            "annual_reports": annual_reports,
            "meetings": meetings,
        },
    )


def get_involved_view(request):
    return render(request, "get-involved.html")


def contact_view(request):
    return render(request, "contact.html")


def stories_view(request):
    category = request.GET.get("category")
    stories = NewsPost.objects.filter(status="published")
    if category:
        stories = stories.filter(category=category)
    return render(
        request,
        "content/stories_list.html",
        {
            "stories": stories,
            "selected_category": category,
        },
    )


def story_detail_view(request, slug):
    story = get_object_or_404(NewsPost, slug=slug, status="published")
    related = NewsPost.objects.filter(status="published").exclude(id=story.id)[:3]
    return render(
        request,
        "content/story_detail.html",
        {
            "story": story,
            "related_stories": related,
        },
    )


def events_view(request):
    now = timezone.now()
    upcoming = Event.objects.filter(published=True, date_time__gte=now)
    past = Event.objects.filter(published=True, date_time__lt=now)
    return render(
        request,
        "content/events_list.html",
        {
            "upcoming_events": upcoming,
            "past_events": past,
        },
    )


def gallery_view(request):
    albums = GalleryAlbum.objects.prefetch_related("images").all()
    images = GalleryImage.objects.filter(photo_consent_confirmed=True)
    return render(
        request,
        "content/gallery.html",
        {
            "albums": albums,
            "images": images,
        },
    )


def resources_view(request):
    category = request.GET.get("category")
    year = request.GET.get("year")
    docs = Document.objects.filter(public=True)
    if category:
        docs = docs.filter(category=category)
    if year:
        docs = docs.filter(year=year)
    years = Document.objects.filter(public=True).values_list("year", flat=True).distinct()
    return render(
        request,
        "content/resources.html",
        {
            "documents": docs,
            "years": sorted(set(years), reverse=True),
            "selected_category": category,
            "selected_year": year,
        },
    )


def volunteer_view(request):
    return render(request, "content/volunteer.html")


def donate_view(request):
    return render(request, "content/donate.html")


def faq_view(request):
    return render(request, "content/faq.html")


def privacy_policy_view(request):
    return render(request, "content/privacy_policy.html")


def terms_view(request):
    return render(request, "content/terms.html")


def safeguarding_policy_view(request):
    return render(request, "content/safeguarding_policy.html")


def thank_you_view(request):
    return render(request, "content/thank_you.html")


def set_language_view(request, lang_code):
    """Switch language between English ('en') and Kiswahili ('sw')."""
    if lang_code in ["en", "sw"]:
        translation.activate(lang_code)
        request.session[translation.LANGUAGE_SESSION_KEY] = lang_code
    return redirect(request.META.get("HTTP_REFERER", "/"))
