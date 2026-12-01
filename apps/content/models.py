from django.db import models
from django.utils.text import slugify
from django.core.exceptions import ValidationError
from django.urls import reverse
from simple_history.models import HistoricalRecords


class Programme(models.Model):
    """
    Four core pillars: Mental Health, Climate Change, Agri-Nutrition, Education.
    """
    title = models.CharField(max_length=150)
    slug = models.SlugField(max_length=160, unique=True, blank=True)
    summary = models.TextField(help_text="Short 1-2 sentence overview for cards and summaries")
    body = models.TextField(help_text="Full detailed description with objectives and impact approach")
    sdg_tags = models.CharField(
        max_length=200,
        help_text="e.g. 'SDG 3: Good health and well-being' or 'SDG 13: Climate action'",
    )
    hero_image = models.ImageField(upload_to="programmes/", blank=True, null=True)
    color_accent = models.CharField(
        max_length=30,
        default="#d4202a",
        help_text="Hex color code for accent border (e.g. #d4202a, #2f8a4a, #e9a63a, #10244f)",
    )
    order = models.PositiveIntegerField(default=0)
    published = models.BooleanField(default=True)

    history = HistoricalRecords()

    class Meta:
        ordering = ["order", "title"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("programme_detail", kwargs={"slug": self.slug})

    def __str__(self):
        return self.title


class NewsPost(models.Model):
    """
    News, community stories, and field updates.
    """
    STATUS_CHOICES = [
        ("draft", "Draft"),
        ("published", "Published"),
    ]
    CATEGORY_CHOICES = [
        ("story", "Community Story"),
        ("update", "Project Update"),
        ("press", "Press Release"),
        ("advocacy", "Youth Advocacy"),
    ]

    title = models.CharField(max_length=255)
    slug = models.SlugField(max_length=260, unique=True, blank=True)
    excerpt = models.TextField(help_text="Brief summary shown on listings and social cards")
    body = models.TextField(help_text="Full article body content")
    cover_image = models.ImageField(upload_to="news/", blank=True, null=True)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default="story")
    author = models.CharField(max_length=100, default="DAA Communications")
    publish_date = models.DateField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="draft")
    photo_consent_confirmed = models.BooleanField(
        default=False,
        help_text="Mandatory check: Confirm that all persons/children photographed have verified consent and no identifiable private details are disclosed.",
    )

    history = HistoricalRecords()

    class Meta:
        ordering = ["-publish_date", "-id"]

    def clean(self):
        # Child safety rule: block publishing without verified photo consent
        if self.status == "published" and not self.photo_consent_confirmed and self.cover_image:
            raise ValidationError(
                {"photo_consent_confirmed": "Child Safety Requirement: You cannot publish a story with a photo without confirming photo consent."}
            )

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        self.clean()
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("news_detail", kwargs={"slug": self.slug})

    def reading_time(self):
        words = len(self.body.split())
        minutes = max(1, round(words / 200))
        return f"{minutes} min read"

    def __str__(self):
        return self.title


class Event(models.Model):
    """
    Upcoming and past events, youth workshops, and community forums.
    """
    title = models.CharField(max_length=255)
    slug = models.SlugField(max_length=260, unique=True, blank=True)
    date_time = models.DateTimeField()
    location = models.CharField(max_length=255, default="Makutano-Kapenguria, West Pokot")
    description = models.TextField()
    registration_link = models.URLField(blank=True, default="", help_text="Optional external registration link")
    published = models.BooleanField(default=True)

    class Meta:
        ordering = ["-date_time"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.title} ({self.date_time.strftime('%d %b %Y')})"


class GalleryAlbum(models.Model):
    """
    Albums for photo collections.
    """
    title = models.CharField(max_length=150)
    slug = models.SlugField(max_length=160, unique=True, blank=True)
    description = models.TextField(blank=True, default="")
    created_at = models.DateField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


class GalleryImage(models.Model):
    """
    Photo entries adhering to safeguarding rules.
    """
    album = models.ForeignKey(GalleryAlbum, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField(upload_to="gallery/")
    caption = models.CharField(max_length=255, blank=True, default="")
    alt_text = models.CharField(max_length=255, help_text="Required descriptive alt text for accessibility")
    photo_consent_confirmed = models.BooleanField(
        default=False,
        help_text="Mandatory check: Confirm photo consent has been obtained. Never disclose a child's full name or exact location.",
    )
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "-id"]

    def clean(self):
        if not self.photo_consent_confirmed:
            raise ValidationError(
                {"photo_consent_confirmed": "Safeguarding rule: Photo consent must be verified prior to uploading/publishing."}
            )

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Image: {self.caption or self.alt_text} ({self.album.title})"


class TeamMember(models.Model):
    """
    Governance Board and Executive leadership matching DAA Constitution.
    """
    ROLE_CHOICES = [
        ("chairperson", "Chairperson"),
        ("vice_chairperson", "Vice Chairperson"),
        ("secretary", "Secretary"),
        ("treasurer", "Treasurer"),
        ("organising_secretary", "Organising Secretary"),
        ("board_member_m", "Board Member (Male)"),
        ("board_member_f", "Board Member (Female)"),
        ("ceo_ex_officio", "Chief Executive Officer (Ex-Officio)"),
        ("staff", "Key Staff / Coordinator"),
        ("youth_champion", "Youth Champion"),
    ]
    CATEGORY_CHOICES = [
        ("board", "Board of Governance"),
        ("management", "Executive / Management"),
        ("youth_lead", "Youth Leadership"),
    ]

    name = models.CharField(max_length=150)
    role = models.CharField(max_length=50, choices=ROLE_CHOICES)
    category = models.CharField(max_length=30, choices=CATEGORY_CHOICES, default="board")
    photo = models.ImageField(upload_to="team/", blank=True, null=True)
    short_bio = models.TextField(blank=True, default="")
    term_start = models.DateField(blank=True, null=True, help_text="Start date of term")
    term_end = models.DateField(blank=True, null=True, help_text="End date of term (max 2 terms of 3 years)")
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["category", "order", "name"]

    def __str__(self):
        return f"{self.name} - {self.get_role_display()}"


class Partner(models.Model):
    """
    Consortium and strategic partners (e.g. Northern Rangelands Trust, AMREF, CEFA, SOMIRENEC, E4Impact).
    """
    name = models.CharField(max_length=150)
    logo = models.ImageField(upload_to="partners/", blank=True, null=True)
    url = models.URLField(blank=True, default="")
    description = models.TextField(blank=True, default="")
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "name"]

    def __str__(self):
        return self.name


class Document(models.Model):
    """
    Public and transparency resources (Constitution, Annual Reports, Audited Accounts).
    """
    CATEGORY_CHOICES = [
        ("constitution", "Constitution"),
        ("annual_report", "Annual Report"),
        ("audited_accounts", "Audited Financial Accounts"),
        ("policy", "Policy & Safeguarding"),
        ("strategic_plan", "Strategic Plan"),
    ]

    title = models.CharField(max_length=200)
    category = models.CharField(max_length=40, choices=CATEGORY_CHOICES)
    file = models.FileField(upload_to="documents/")
    year = models.PositiveIntegerField(default=2024, help_text="Year of publication or reporting period")
    public = models.BooleanField(default=True, help_text="Show in public downloads list")
    uploaded_at = models.DateTimeField(auto_now_add=True)

    history = HistoricalRecords()

    class Meta:
        ordering = ["-year", "category", "title"]

    def __str__(self):
        return f"{self.title} ({self.year})"


class ImpactFigure(models.Model):
    """
    Verified impact metrics. Only published figures appear on public pages.
    """
    label = models.CharField(max_length=150, help_text="e.g. 'Children supported in school', 'Youth reached with mental health peer sessions'")
    value = models.CharField(max_length=50, help_text="e.g. '1,200+', '24'")
    source_note = models.CharField(max_length=255, help_text="e.g. 'Annual Report 2024, Section 3'")
    as_of_date = models.DateField(help_text="Verification date")
    published = models.BooleanField(default=False)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "-as_of_date"]

    def __str__(self):
        return f"{self.value} {self.label} (Source: {self.source_note})"


class Testimonial(models.Model):
    """
    Beneficiary and community partner quotes. Only displays if consent_given is True.
    """
    quote = models.TextField()
    name = models.CharField(max_length=100, help_text="First name or title only for children/beneficiaries to protect privacy")
    role = models.CharField(max_length=100, help_text="e.g. 'Youth Leader, Kapenguria' or 'Community Elder'")
    photo = models.ImageField(upload_to="testimonials/", blank=True, null=True)
    consent_given = models.BooleanField(default=False, help_text="Mandatory: Verified consent for public display")
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return f"Testimonial from {self.name} ({'Consent verified' if self.consent_given else 'NO consent'})"
