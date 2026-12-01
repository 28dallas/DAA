from django.db import models
from simple_history.models import HistoricalRecords


class SiteSettings(models.Model):
    """
    Singleton model for global organization settings editable by DAA staff.
    """
    site_title = models.CharField(
        max_length=150,
        default="Dreams Alive Africa",
        help_text="Name of the organisation",
    )
    tagline = models.CharField(
        max_length=255,
        default="Youth-led. Community-owned. Based in Kapenguria, West Pokot.",
        help_text="Primary slogan or short positioning statement",
    )
    email = models.EmailField(
        default="info@dreamsaliveafrica.org",
        help_text="Primary public inquiry email",
    )
    phone = models.CharField(
        max_length=50,
        blank=True,
        default="",
        help_text="Official telephone or mobile number (leave blank if none)",
    )
    whatsapp_number = models.CharField(
        max_length=50,
        blank=True,
        default="",
        help_text="WhatsApp click-to-chat number with country code (e.g. 254712345678). Hidden if empty.",
    )
    postal_address = models.CharField(
        max_length=200,
        default="P.O. Box 182 - 30600, Kapenguria, Kenya",
        help_text="Official registered postal address",
    )
    physical_location = models.CharField(
        max_length=255,
        default="Makutano-Kapenguria, West Pokot County, Kenya",
        help_text="Physical office address",
    )
    facebook_url = models.URLField(
        default="https://www.facebook.com/DreamsAliveAfrica1/",
        blank=True,
        help_text="Facebook page URL",
    )
    twitter_url = models.URLField(
        blank=True,
        default="",
        help_text="Twitter / X profile URL",
    )
    linkedin_url = models.URLField(
        blank=True,
        default="",
        help_text="LinkedIn page URL",
    )
    youtube_url = models.URLField(
        blank=True,
        default="",
        help_text="YouTube channel URL",
    )

    # Hero Banner Customization
    hero_headline = models.CharField(
        max_length=255,
        default="Children and young people in West Pokot deserve a future that is alive.",
        help_text="Homepage hero main headline",
    )
    hero_subtext = models.TextField(
        default="Since 2019, Dreams Alive Africa has worked so that every child and young person in West Pokot County can learn, stay healthy and grow up resilient.",
        help_text="Homepage hero supporting paragraph",
    )
    hero_image = models.ImageField(
        upload_to="hero/",
        blank=True,
        null=True,
        help_text="Optional custom hero image (falls back to assets/img/hero.jpg)",
    )

    # Financial / Giving Information
    mpesa_paybill = models.CharField(
        max_length=50,
        blank=True,
        default="",
        help_text="M-Pesa Paybill number (e.g. 247247). Clearly marked placeholder if to be added.",
    )
    mpesa_account_number = models.CharField(
        max_length=50,
        blank=True,
        default="",
        help_text="M-Pesa Paybill account reference name",
    )
    mpesa_till_number = models.CharField(
        max_length=50,
        blank=True,
        default="",
        help_text="M-Pesa Buy Goods / Till number",
    )
    bank_name = models.CharField(
        max_length=100,
        blank=True,
        default="",
        help_text="Bank name (e.g. Kenya Commercial Bank / Equity Bank)",
    )
    bank_branch = models.CharField(
        max_length=100,
        blank=True,
        default="",
        help_text="Bank branch (e.g. Kapenguria Branch)",
    )
    bank_account_name = models.CharField(
        max_length=150,
        blank=True,
        default="",
        help_text="Account name matching official registration",
    )
    bank_account_number = models.CharField(
        max_length=50,
        blank=True,
        default="",
        help_text="Bank account number",
    )
    bank_swift_code = models.CharField(
        max_length=50,
        blank=True,
        default="",
        help_text="SWIFT / BIC code for international wires",
    )

    # Footer Information
    footer_text = models.TextField(
        default="A youth-led community based organisation advancing the rights of children and young people in West Pokot County through mental health, climate action, agri-nutrition and education.",
        help_text="Footer mission description",
    )

    history = HistoricalRecords()

    class Meta:
        verbose_name = "Site Settings"
        verbose_name_plural = "Site Settings"

    def save(self, *args, **kwargs):
        # Enforce singleton
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def load(cls):
        obj, created = cls.objects.get_or_create(pk=1)
        return obj

    def __str__(self):
        return "Dreams Alive Africa - Site Settings"
