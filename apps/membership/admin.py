import csv
from django.contrib import admin, messages
from django.http import HttpResponse
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings
from simple_history.admin import SimpleHistoryAdmin
from .models import Member, MembershipApplication, Renewal


def export_as_csv(modeladmin, request, queryset):
    """Generic CSV export for staff."""
    meta = modeladmin.model._meta
    field_names = [field.name for field in meta.fields]

    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = f"attachment; filename={meta.verbose_name_plural.lower()}_{timezone.now().strftime('%Y%m%d')}.csv"
    writer = csv.writer(response)

    writer.writerow(field_names)
    for obj in queryset:
        writer.writerow([getattr(obj, field) for field in field_names])

    return response


export_as_csv.short_description = "Export Selected to CSV"


@admin.register(Member)
class MemberAdmin(SimpleHistoryAdmin):
    list_display = ("membership_number", "full_name", "membership_type", "status", "phone", "email", "date_of_admission", "is_employee")
    list_filter = ("status", "membership_type", "sub_county", "is_employee", "date_of_admission")
    search_fields = ("membership_number", "full_name", "phone", "email", "physical_address")
    actions = [export_as_csv]

    fieldsets = (
        ("Personal Information", {"fields": ("membership_number", "full_name", "phone", "email", "physical_address", "sub_county", "ward")}),
        ("Membership Status", {"fields": ("membership_type", "status", "date_of_admission")}),
        ("Employee Conflict of Interest", {"fields": ("is_employee", "employment_end_date")}),
        ("Cessation Details", {"fields": ("date_of_cessation", "cessation_reason")}),
        ("Administrative Notes", {"fields": ("notes",)}),
    )


@admin.register(MembershipApplication)
class MembershipApplicationAdmin(SimpleHistoryAdmin):
    list_display = ("id", "full_name", "phone", "email", "sub_county", "proposer_identifier", "seconder_identifier", "status", "created_at")
    list_filter = ("status", "sub_county", "is_adult", "created_at")
    search_fields = ("full_name", "phone", "email", "proposer_identifier", "seconder_identifier")
    actions = ["approve_applications", "reject_applications", export_as_csv]

    def approve_applications(self, request, queryset):
        """
        Approve applications by Board resolution: creates active Member record,
        generates membership number, and sends approval email.
        """
        approved_count = 0
        for app in queryset.filter(status__in=["submitted", "under_review"]):
            mem_no = Member.generate_membership_number()
            member = Member.objects.create(
                membership_number=mem_no,
                full_name=app.full_name,
                phone=app.phone,
                email=app.email,
                physical_address=app.physical_address,
                sub_county=app.sub_county,
                ward=app.ward,
                membership_type="ordinary",
                status="active",
                date_of_admission=timezone.now().date(),
            )
            app.status = "approved"
            app.reviewed_at = timezone.now()
            app.reviewed_by = request.user.username or "Board of Governance"
            app.created_member = member
            app.save()

            # Create initial renewal record for joining year
            Renewal.objects.create(
                member=member,
                year=timezone.now().year,
                amount=1000.00,
                status="paid",
                paid_date=timezone.now().date(),
                payment_reference="JOINING-FEE-VERIFIED",
                receipt_number=f"REC-{mem_no}",
            )

            # Send email to applicant
            try:
                send_mail(
                    subject="Congratulations! Dreams Alive Africa Membership Approved",
                    message=(
                        f"Dear {app.full_name},\n\n"
                        f"We are delighted to inform you that your application for Ordinary Membership has been approved by the Board of Governance.\n\n"
                        f"Your Official Membership Number is: {mem_no}\n"
                        f"Date of Admission: {member.date_of_admission.strftime('%d %B %Y')}\n\n"
                        f"As an Ordinary Member, you govern DAA, vote at General Meetings, and can stand for elective office in accordance with the DAA Constitution.\n\n"
                        f"Welcome to Dreams Alive Africa!\n\n"
                        f"Warm regards,\n"
                        f"The Secretary\n"
                        f"Dreams Alive Africa, Makutano-Kapenguria"
                    ),
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[app.email],
                    fail_silently=True,
                )
            except Exception:
                pass
            approved_count += 1

        self.message_user(request, f"{approved_count} applications approved and enrolled into the Member Register.", messages.SUCCESS)

    approve_applications.short_description = "Approve Application(s) by Board Decision"

    def reject_applications(self, request, queryset):
        """
        Rejects application per Constitution Clause 5.5 (no reasons given).
        """
        count = 0
        for app in queryset.filter(status__in=["submitted", "under_review"]):
            app.status = "rejected"
            app.reviewed_at = timezone.now()
            app.reviewed_by = request.user.username or "Board of Governance"
            app.save()

            try:
                send_mail(
                    subject="Dreams Alive Africa - Membership Application Status",
                    message=(
                        f"Dear {app.full_name},\n\n"
                        f"Thank you for your interest in joining Dreams Alive Africa.\n\n"
                        f"Following the review of your application by the Board of Governance at its recent meeting, we regret to inform you that your application was not approved at this time.\n\n"
                        f"We appreciate your support for the youth and children of West Pokot County.\n\n"
                        f"Kind regards,\n"
                        f"The Secretary\n"
                        f"Dreams Alive Africa"
                    ),
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[app.email],
                    fail_silently=True,
                )
            except Exception:
                pass
            count += 1

        self.message_user(request, f"{count} applications marked as rejected.", messages.WARNING)

    reject_applications.short_description = "Reject Application(s) (Per Clause 5.5)"


@admin.register(Renewal)
class RenewalAdmin(SimpleHistoryAdmin):
    list_display = ("member", "year", "amount", "status", "payment_reference", "paid_date")
    list_filter = ("year", "status")
    search_fields = ("member__membership_number", "member__full_name", "payment_reference")
    actions = [export_as_csv]
