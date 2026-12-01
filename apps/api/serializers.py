from rest_framework import serializers
from membership.models import MembershipApplication, Member
from donations.models import Donation
from .models import ContactInquiry, PartnershipInquiry, VolunteerApplication, NewsletterSubscriber


class ContactInquirySerializer(serializers.ModelSerializer):
    # Spam honeypot
    website_hp = serializers.CharField(required=False, allow_blank=True, write_only=True)

    class Meta:
        model = ContactInquiry
        fields = ["name", "email", "subject", "message", "website_hp"]

    def validate(self, attrs):
        if attrs.get("website_hp"):
            raise serializers.ValidationError({"detail": "Spam detected."})
        attrs.pop("website_hp", None)
        return attrs


class PartnershipInquirySerializer(serializers.ModelSerializer):
    website_hp = serializers.CharField(required=False, allow_blank=True, write_only=True)

    class Meta:
        model = PartnershipInquiry
        fields = ["organisation", "contact", "email", "message", "website_hp"]

    def validate(self, attrs):
        if attrs.get("website_hp"):
            raise serializers.ValidationError({"detail": "Spam detected."})
        attrs.pop("website_hp", None)
        return attrs


class VolunteerApplicationSerializer(serializers.ModelSerializer):
    website_hp = serializers.CharField(required=False, allow_blank=True, write_only=True)

    class Meta:
        model = VolunteerApplication
        fields = ["full_name", "email", "phone", "sub_county", "skills", "areas_of_interest", "availability", "message", "website_hp"]

    def validate(self, attrs):
        if attrs.get("website_hp"):
            raise serializers.ValidationError({"detail": "Spam detected."})
        attrs.pop("website_hp", None)
        return attrs


class NewsletterSubscriberSerializer(serializers.ModelSerializer):
    class Meta:
        model = NewsletterSubscriber
        fields = ["email", "consent_given"]


class MembershipApplicationSerializer(serializers.ModelSerializer):
    website_hp = serializers.CharField(required=False, allow_blank=True, write_only=True)

    class Meta:
        model = MembershipApplication
        fields = [
            "full_name",
            "phone",
            "email",
            "physical_address",
            "sub_county",
            "ward",
            "is_adult",
            "proposer_identifier",
            "seconder_identifier",
            "payment_proof",
            "agree_constitution",
            "website_hp",
        ]

    def validate_proposer_identifier(self, value):
        # Validate proposer exists and is active in Member register
        val = value.strip()
        exists = Member.objects.filter(membership_number__iexact=val).exists() or Member.objects.filter(full_name__iexact=val, status="active").exists()
        if not exists:
            # Allow fallback if no members seeded yet or warn
            if Member.objects.exists():
                raise serializers.ValidationError(
                    "Proposer must be an active registered member of DAA. Please verify their full name or membership number."
                )
        return value

    def validate_seconder_identifier(self, value):
        val = value.strip()
        exists = Member.objects.filter(membership_number__iexact=val).exists() or Member.objects.filter(full_name__iexact=val, status="active").exists()
        if not exists:
            if Member.objects.exists():
                raise serializers.ValidationError(
                    "Seconder must be an active registered member of DAA. Please verify their full name or membership number."
                )
        return value

    def validate(self, attrs):
        if attrs.get("website_hp"):
            raise serializers.ValidationError({"detail": "Spam detected."})
        attrs.pop("website_hp", None)
        if not attrs.get("agree_constitution"):
            raise serializers.ValidationError({"agree_constitution": "You must agree to follow the DAA Constitution."})
        return attrs


class MpesaDonationSerializer(serializers.Serializer):
    donor_name = serializers.CharField(max_length=150, default="Anonymous Donor", required=False)
    email = serializers.EmailField(required=False, allow_blank=True)
    phone = serializers.CharField(max_length=30)
    amount = serializers.DecimalField(max_digits=10, decimal_places=2, min_value=10)
    purpose = serializers.ChoiceField(choices=Donation.PURPOSE_CHOICES, default="general")
    is_anonymous = serializers.BooleanField(default=False, required=False)
