from django.db import models
from simple_history.models import HistoricalRecords


class Donation(models.Model):
    """
    Online & offline donations, membership fee payments and renewals via M-Pesa or Bank.
    """
    PURPOSE_CHOICES = [
        ("general", "General Fund - Where Needed Most"),
        ("mental_health", "Mental Health Programme"),
        ("climate", "Climate Change & Tree Planting"),
        ("agri_nutrition", "Agri-Nutrition & Food Security"),
        ("education", "Education & School Transition"),
        ("membership_joining", "Membership Joining Fee (KSh 2,000)"),
        ("membership_renewal", "Annual Membership Renewal (KSh 1,000)"),
    ]
    STATUS_CHOICES = [
        ("pending", "Pending (Awaiting STK Push / Processing)"),
        ("completed", "Completed (Funds Received)"),
        ("failed", "Failed / Cancelled by User"),
        ("refunded", "Refunded"),
    ]
    PAYMENT_METHOD_CHOICES = [
        ("mpesa_stk", "M-Pesa STK Push"),
        ("mpesa_manual", "M-Pesa Paybill / Till Manual"),
        ("bank", "Bank Transfer"),
        ("in_kind", "In-Kind Donation"),
    ]

    donor_name = models.CharField(max_length=150, default="Anonymous Donor")
    email = models.EmailField(blank=True, default="")
    phone = models.CharField(max_length=40, help_text="M-Pesa registered phone number (254XXXXXXXXX)")
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.CharField(max_length=10, default="KES")
    purpose = models.CharField(max_length=30, choices=PURPOSE_CHOICES, default="general")
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES, default="mpesa_stk")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    is_anonymous = models.BooleanField(default=False)

    # Daraja STK Push Tracking
    merchant_request_id = models.CharField(max_length=100, blank=True, default="", db_index=True)
    checkout_request_id = models.CharField(max_length=100, blank=True, default="", db_index=True)
    mpesa_receipt_number = models.CharField(max_length=100, blank=True, default="", db_index=True)
    result_code = models.CharField(max_length=20, blank=True, default="")
    result_desc = models.CharField(max_length=255, blank=True, default="")
    raw_callback_data = models.TextField(blank=True, default="")

    receipt_sent = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    history = HistoricalRecords()

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        name = "Anonymous" if self.is_anonymous else self.donor_name
        return f"{self.currency} {self.amount:,.2f} from {name} ({self.get_status_display()})"
