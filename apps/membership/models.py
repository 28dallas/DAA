import datetime
from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone
from simple_history.models import HistoricalRecords


def validate_file_size(value):
    """Enforce max 5MB upload size for payment proofs."""
    limit = 5 * 1024 * 1024
    if value.size > limit:
        raise ValidationError("File too large. Size should not exceed 5 MB.")


class Member(models.Model):
    """
    Official Member Register matching Clause 5.6 of the DAA Constitution.
    """
    TYPE_CHOICES = [
        ("ordinary", "Ordinary Member (KSh 2,000 joining, KSh 1,000/yr renewal)"),
        ("honorary", "Honorary Member (KSh 10,000 one-off, non-voting)"),
    ]
    STATUS_CHOICES = [
        ("active", "Active (In good standing)"),
        ("overdue", "Default in Subscription (>3 months - Eligible for Board Review)"),
        ("resigned", "Resigned (Clause 5.8: 30 days written notice)"),
        ("removed", "Removed by AGM Resolution (Clause 5.9)"),
        ("deceased", "Deceased"),
        ("inactive", "Inactive"),
    ]
    SUB_COUNTIES = [
        ("kapenguria", "Kapenguria Sub-County"),
        ("sigor", "Sigor Sub-County"),
        ("kacheliba", "Kacheliba Sub-County"),
        ("pokot_south", "Pokot South Sub-County"),
    ]

    membership_number = models.CharField(
        max_length=50,
        unique=True,
        db_index=True,
        help_text="Format: DAA-YYYY-XXXX (e.g. DAA-2026-0001)",
    )
    full_name = models.CharField(max_length=150)
    phone = models.CharField(max_length=40)
    email = models.EmailField()
    physical_address = models.CharField(max_length=255)
    sub_county = models.CharField(max_length=50, choices=SUB_COUNTIES, default="kapenguria")
    ward = models.CharField(max_length=100, blank=True, default="")
    membership_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default="ordinary")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="active")
    date_of_admission = models.DateField(default=timezone.now)

    # Cessation tracking (Clause 5.8, 5.9)
    date_of_cessation = models.DateField(blank=True, null=True)
    cessation_reason = models.TextField(blank=True, default="")

    # Employee Conflict of Interest (Clause 5.3: Not eligible while employed and for 2 years after)
    is_employee = models.BooleanField(
        default=False,
        help_text="Check if currently an employee of DAA (Ineligible for membership while employed).",
    )
    employment_end_date = models.DateField(
        blank=True,
        null=True,
        help_text="Date when employment ended (Must observe 2-year cooling-off period before joining).",
    )

    notes = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    history = HistoricalRecords()

    class Meta:
        ordering = ["membership_number"]

    def clean(self):
        if self.is_employee:
            raise ValidationError(
                {"is_employee": "DAA Constitution Clause 5.3: Employees of DAA are not eligible for membership while employed."}
            )
        if self.employment_end_date:
            two_years = self.employment_end_date + datetime.timedelta(days=730)
            if timezone.now().date() < two_years:
                raise ValidationError(
                    {"employment_end_date": f"DAA Constitution Clause 5.3: Former employees cannot be members for 2 years after leaving (Eligible after {two_years.strftime('%d %b %Y')})."}
                )

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)

    @classmethod
    def generate_membership_number(cls, year=None):
        """Generates sequential format DAA-YYYY-0001."""
        if not year:
            year = timezone.now().year
        prefix = f"DAA-{year}-"
        last_member = cls.objects.filter(membership_number__startswith=prefix).order_by("-membership_number").first()
        if last_member:
            try:
                last_seq = int(last_member.membership_number.split("-")[-1])
                new_seq = last_seq + 1
            except ValueError:
                new_seq = 1
        else:
            new_seq = 1
        return f"{prefix}{new_seq:04d}"

    def __str__(self):
        return f"{self.membership_number} - {self.full_name}"


class MembershipApplication(models.Model):
    """
    Online & offline applications pending Board review at next meeting.
    """
    STATUS_CHOICES = [
        ("submitted", "Submitted (Pending Review)"),
        ("under_review", "Under Review by Board"),
        ("approved", "Approved (Member record created)"),
        ("rejected", "Rejected (Board decision)"),
        ("withdrawn", "Withdrawn by Applicant"),
    ]
    SUB_COUNTIES = [
        ("kapenguria", "Kapenguria Sub-County"),
        ("sigor", "Sigor Sub-County"),
        ("kacheliba", "Kacheliba Sub-County"),
        ("pokot_south", "Pokot South Sub-County"),
    ]

    full_name = models.CharField(max_length=150)
    phone = models.CharField(max_length=40)
    email = models.EmailField()
    physical_address = models.CharField(max_length=255)
    sub_county = models.CharField(max_length=50, choices=SUB_COUNTIES, default="kapenguria")
    ward = models.CharField(max_length=100, blank=True, default="")
    is_adult = models.BooleanField(
        default=False,
        help_text="Confirmation that the applicant is at least 18 years of age.",
    )

    # Proposer and Seconder (must be existing active members)
    proposer_identifier = models.CharField(
        max_length=150,
        help_text="Full Name or Membership Number of Proposer (must be an active DAA member)",
    )
    seconder_identifier = models.CharField(
        max_length=150,
        help_text="Full Name or Membership Number of Seconder (must be an active DAA member)",
    )

    payment_proof = models.FileField(
        upload_to="membership_proofs/%Y/%m/",
        validators=[validate_file_size],
        help_text="Proof of payment for KSh 2,000 joining fee (PNG, JPG, PDF - Max 5MB)",
    )
    agree_constitution = models.BooleanField(
        default=False,
        help_text="I agree to follow the DAA Constitution.",
    )

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="submitted")
    created_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(blank=True, null=True)
    reviewed_by = models.CharField(max_length=100, blank=True, default="")
    created_member = models.ForeignKey(
        Member,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="application_source",
    )

    history = HistoricalRecords()

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Application #{self.id}: {self.full_name} ({self.get_status_display()})"


class Renewal(models.Model):
    """
    Yearly subscription renewals (Clause 6.1: Due by 31 March each year).
    """
    STATUS_CHOICES = [
        ("paid", "Paid"),
        ("pending", "Pending"),
        ("overdue", "Overdue (Default >3 months)"),
    ]

    member = models.ForeignKey(Member, on_delete=models.CASCADE, related_name="renewals")
    year = models.PositiveIntegerField(default=timezone.now().year)
    amount = models.DecimalField(max_digits=10, decimal_places=2, default=1000.00)
    payment_reference = models.CharField(max_length=100, blank=True, default="")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    paid_date = models.DateField(blank=True, null=True)
    receipt_number = models.CharField(max_length=100, blank=True, default="")

    history = HistoricalRecords()

    class Meta:
        unique_together = ("member", "year")
        ordering = ["-year", "member"]

    def __str__(self):
        return f"{self.member.full_name} - Renewal {self.year} ({self.get_status_display()})"
