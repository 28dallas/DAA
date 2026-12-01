import json
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.throttling import AnonRateThrottle
from django.core.mail import send_mail
from django.conf import settings
from donations.models import Donation
from donations.daraja import trigger_stk_push
from .serializers import (
    ContactInquirySerializer,
    PartnershipInquirySerializer,
    VolunteerApplicationSerializer,
    NewsletterSubscriberSerializer,
    MembershipApplicationSerializer,
    MpesaDonationSerializer,
)


class BaseFormAPIView(APIView):
    throttle_classes = [AnonRateThrottle]


class ContactInquiryAPIView(BaseFormAPIView):
    def post(self, request, *args, **kwargs):
        serializer = ContactInquirySerializer(data=request.data)
        if serializer.is_valid():
            inquiry = serializer.save()
            # Send notification email if configured
            try:
                send_mail(
                    subject=f"[DAA Contact] {inquiry.subject}",
                    message=f"From: {inquiry.name} <{inquiry.email}>\n\nMessage:\n{inquiry.message}",
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[settings.DEFAULT_FROM_EMAIL],
                    fail_silently=True,
                )
            except Exception:
                pass
            return Response(
                {"status": "ok", "message": "Thank you. Your message has been received and our team will get back to you shortly."},
                status=status.HTTP_201_CREATED,
            )
        return Response({"errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)


class PartnershipInquiryAPIView(BaseFormAPIView):
    def post(self, request, *args, **kwargs):
        serializer = PartnershipInquirySerializer(data=request.data)
        if serializer.is_valid():
            inquiry = serializer.save()
            try:
                send_mail(
                    subject=f"[DAA Partnership] New enquiry from {inquiry.organisation}",
                    message=f"Contact: {inquiry.contact} ({inquiry.email})\nOrganisation: {inquiry.organisation}\n\nMessage:\n{inquiry.message}",
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[settings.DEFAULT_FROM_EMAIL],
                    fail_silently=True,
                )
            except Exception:
                pass
            return Response(
                {"status": "ok", "message": "Thank you for reaching out. The Organising Secretary will contact you soon."},
                status=status.HTTP_201_CREATED,
            )
        return Response({"errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)


class VolunteerApplicationAPIView(BaseFormAPIView):
    def post(self, request, *args, **kwargs):
        serializer = VolunteerApplicationSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(
                {"status": "ok", "message": "Thank you for volunteering with Dreams Alive Africa! We will reach out to connect."},
                status=status.HTTP_201_CREATED,
            )
        return Response({"errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)


class NewsletterSubscribeAPIView(BaseFormAPIView):
    def post(self, request, *args, **kwargs):
        serializer = NewsletterSubscriberSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(
                {"status": "ok", "message": "Thank you for subscribing to Dreams Alive Africa updates."},
                status=status.HTTP_201_CREATED,
            )
        return Response({"errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)


class MembershipApplicationAPIView(BaseFormAPIView):
    def post(self, request, *args, **kwargs):
        serializer = MembershipApplicationSerializer(data=request.data)
        if serializer.is_valid():
            application = serializer.save()
            # Send confirmation email
            try:
                send_mail(
                    subject="Dreams Alive Africa - Membership Application Received",
                    message=(
                        f"Dear {application.full_name},\n\n"
                        f"Thank you for applying to become an Ordinary Member of Dreams Alive Africa (DAA).\n"
                        f"Your application has been received and will be reviewed at the next Board of Governance meeting in accordance with our Constitution.\n\n"
                        f"Kind regards,\nBoard of Governance\nDreams Alive Africa, Kapenguria"
                    ),
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[application.email],
                    fail_silently=True,
                )
            except Exception:
                pass
            return Response(
                {"status": "ok", "message": "Thank you. Your membership application and proof of payment have been submitted successfully for Board review."},
                status=status.HTTP_201_CREATED,
            )
        return Response({"errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)


class MpesaDonationAPIView(BaseFormAPIView):
    def post(self, request, *args, **kwargs):
        serializer = MpesaDonationSerializer(data=request.data)
        if serializer.is_valid():
            data = serializer.validated_data
            phone = data["phone"]
            amount = data["amount"]
            # Trigger STK Push via Daraja helper
            res = trigger_stk_push(
                phone_number=phone,
                amount=amount,
                account_reference=f"DAA-{data['purpose'][:10].upper()}",
                transaction_desc="Donation to Dreams Alive Africa",
            )
            donation = Donation.objects.create(
                donor_name=data.get("donor_name", "Anonymous"),
                email=data.get("email", ""),
                phone=phone,
                amount=amount,
                purpose=data.get("purpose", "general"),
                is_anonymous=data.get("is_anonymous", False),
                merchant_request_id=res.get("MerchantRequestID", ""),
                checkout_request_id=res.get("CheckoutRequestID", ""),
                status="pending" if res.get("ResponseCode") == "0" else "failed",
                raw_callback_data=json.dumps(res),
            )
            if res.get("ResponseCode") == "0":
                return Response(
                    {
                        "status": "ok",
                        "message": "STK Push sent to your mobile phone. Please enter your M-Pesa PIN to complete payment.",
                        "checkout_request_id": res.get("CheckoutRequestID"),
                    },
                    status=status.HTTP_200_OK,
                )
            else:
                return Response(
                    {"status": "error", "message": res.get("CustomerMessage", "Unable to trigger STK push. Please check your phone number.")},
                    status=status.HTTP_400_BAD_REQUEST,
                )
        return Response({"errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)


class MpesaCallbackAPIView(APIView):
    authentication_classes = []
    permission_classes = []

    def post(self, request, *args, **kwargs):
        """
        Idempotent callback handler for Safaricom Daraja STK Push callbacks.
        Never logs sensitive PIN or raw customer data to public logs.
        """
        body = request.data
        stk_callback = body.get("Body", {}).get("stkCallback", {})
        checkout_id = stk_callback.get("CheckoutRequestID")
        result_code = str(stk_callback.get("ResultCode"))
        result_desc = stk_callback.get("ResultDesc")

        if checkout_id:
            try:
                donation = Donation.objects.get(checkout_request_id=checkout_id)
                donation.result_code = result_code
                donation.result_desc = result_desc
                donation.raw_callback_data = json.dumps(body)

                if result_code == "0":
                    donation.status = "completed"
                    # Extract receipt number
                    items = stk_callback.get("CallbackMetadata", {}).get("Item", [])
                    for item in items:
                        if item.get("Name") == "MpesaReceiptNumber":
                            donation.mpesa_receipt_number = str(item.get("Value"))
                else:
                    donation.status = "failed"

                donation.save()
            except Donation.DoesNotExist:
                pass

        return Response({"ResultCode": 0, "ResultDesc": "Accepted"}, status=status.HTTP_200_OK)
