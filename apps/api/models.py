import uuid
from django.db import models
from simple_history.models import HistoricalRecords


class ContactInquiry(models.Model):
    """
    Submissions from /contact/ form.
    """
    name = models.CharField(max_length=150)
    email = models.EmailField()
    subject = models.CharField(max_length=200)
    message = models.TextField()
    is_handled = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    history = HistoricalRecords()

    class Meta:
        verbose_name = "Contact Inquiry"
        verbose_name_plural = "Contact Inquiries"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.subject} from {self.name} ({self.created_at.strftime('%d %b %Y')})"


class PartnershipInquiry(models.Model):
    """
    Submissions from /get-involved/#partner form.
    """
    organisation = models.CharField(max_length=200)
    contact = models.CharField(max_length=150)
    email = models.EmailField()
    message = models.TextField()
    is_handled = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    history = HistoricalRecords()

    class Meta:
        verbose_name = "Partnership Inquiry"
        verbose_name_plural = "Partnership Inquiries"
        ordering = ["-created_at"]

    def __str__(self):
        return f"Partnership: {self.organisation} ({self.contact})"


class VolunteerApplication(models.Model):
    """
    Submissions from /volunteer/ form.
    """
    full_name = models.CharField(max_length=150)
    email = models.EmailField()
    phone = models.CharField(max_length=50)
    sub_county = models.CharField(max_length=100, default="Kapenguria")
    skills = models.CharField(max_length=255, help_text="e.g. Teaching, counseling, farming, youth mentorship")
    areas_of_interest = models.CharField(
        max_length=200,
        help_text="e.g. Mental Health, Climate Action, Agri-Nutrition, Education",
    )
    availability = models.CharField(max_length=100, default="Part-time weekends")
    message = models.TextField(blank=True, default="")
    is_handled = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    history = HistoricalRecords()

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Volunteer: {self.full_name} ({self.skills})"


class NewsletterSubscriber(models.Model):
    """
    Newsletter double opt-in subscriptions.
    """
    email = models.EmailField(unique=True)
    is_verified = models.BooleanField(default=False)
    verification_token = models.UUIDField(default=uuid.uuid4, editable=False)
    consent_given = models.BooleanField(
        default=True,
        help_text="GDPR / Kenya Data Protection Act 2019 consent confirmation.",
    )
    subscribed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-subscribed_at"]

    def __str__(self):
        return f"{self.email} ({'Verified' if self.is_verified else 'Pending verification'})"
