from django.contrib import admin
from simple_history.admin import SimpleHistoryAdmin
from .models import Meeting, MeetingMinute


class MeetingMinuteInline(admin.StackedInline):
    model = MeetingMinute
    extra = 0


@admin.register(Meeting)
class MeetingAdmin(SimpleHistoryAdmin):
    list_display = ("title", "meeting_type", "date_time", "notice_date", "actual_notice_days", "required_notice_days", "is_public", "is_completed")
    list_filter = ("meeting_type", "is_public", "is_completed")
    search_fields = ("title", "location", "agenda")
    inlines = [MeetingMinuteInline]

    def actual_notice_days(self, obj):
        return f"{obj.actual_notice_days()} days"
    actual_notice_days.short_description = "Notice Days Given"

    def required_notice_days(self, obj):
        return f"{obj.required_notice_days()} days"
    required_notice_days.short_description = "Required Notice"


@admin.register(MeetingMinute)
class MeetingMinuteAdmin(admin.ModelAdmin):
    list_display = ("title", "meeting", "recorded_by", "uploaded_at")
    search_fields = ("title", "recorded_by", "summary")
