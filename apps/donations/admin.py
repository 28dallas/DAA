import csv
from django.contrib import admin
from django.http import HttpResponse
from django.utils import timezone
from simple_history.admin import SimpleHistoryAdmin
from .models import Donation


def export_donations_csv(modeladmin, request, queryset):
    meta = modeladmin.model._meta
    field_names = ["id", "donor_name", "email", "phone", "amount", "currency", "purpose", "payment_method", "status", "mpesa_receipt_number", "created_at"]
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = f"attachment; filename=daa_donations_{timezone.now().strftime('%Y%m%d')}.csv"
    writer = csv.writer(response)
    writer.writerow(field_names)
    for obj in queryset:
        writer.writerow([getattr(obj, f) for f in field_names])
    return response


export_donations_csv.short_description = "Export Donations to CSV"


@admin.register(Donation)
class DonationAdmin(SimpleHistoryAdmin):
    list_display = ("id", "donor_display", "amount_display", "purpose", "payment_method", "status", "mpesa_receipt_number", "created_at")
    list_filter = ("status", "payment_method", "purpose", "created_at")
    search_fields = ("donor_name", "phone", "email", "mpesa_receipt_number", "checkout_request_id")
    actions = [export_donations_csv]

    def donor_display(self, obj):
        return "Anonymous Donor" if obj.is_anonymous else obj.donor_name
    donor_display.short_description = "Donor"

    def amount_display(self, obj):
        return f"{obj.currency} {obj.amount:,.2f}"
    amount_display.short_description = "Amount"
