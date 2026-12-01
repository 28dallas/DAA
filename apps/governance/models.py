from django.db import models
from django.utils import timezone
from django.core.exceptions import ValidationError
from simple_history.models import HistoricalRecords


class Meeting(models.Model):
    """
    General Meetings and Board Meetings with constitutional notice checks.
    """
    MEETING_TYPES = [
        ("agm", "Annual General Meeting (30 days notice required)"),
        ("sgm", "Special General Meeting (30 days notice required)"),
        ("requisition", "Requisition Meeting (21 days notice required)"),
        ("board", "Board of Governance Meeting (14 days notice required)"),
    ]

    title = models.CharField(max_length=200)
    meeting_type = models.CharField(max_length=20, choices=MEETING_TYPES, default="board")
    date_time = models.DateTimeField(help_text="Scheduled date and time of the meeting")
    notice_date = models.DateField(default=timezone.now, help_text="Date the notice was issued to members")
    location = models.CharField(max_length=255, default="DAA Offices, Makutano-Kapenguria")
    agenda = models.TextField(help_text="Items on the meeting agenda")
    is_public = models.BooleanField(
        default=True,
        help_text="Display on the public website Governance & Notices page",
    )
    is_completed = models.BooleanField(default=False)

    history = HistoricalRecords()

    class Meta:
        ordering = ["-date_time"]

    def required_notice_days(self):
        if self.meeting_type in ["agm", "sgm"]:
            return 30
        elif self.meeting_type == "requisition":
            return 21
        else:
            return 14

    def actual_notice_days(self):
        if self.date_time and self.notice_date:
            diff = (self.date_time.date() - self.notice_date).days
            return diff
        return 0

    def clean(self):
        req = self.required_notice_days()
        act = self.actual_notice_days()
        if act < req:
            # We provide a notice warning
            raise ValidationError(
                {
                    "notice_date": f"Notice period warning: Clause requires at least {req} days notice for {self.get_meeting_type_display()}. Notice given is only {act} days."
                }
            )

    def __str__(self):
        return f"{self.title} ({self.date_time.strftime('%d %b %Y')})"


class MeetingMinute(models.Model):
    """
    Private internal minutes archive (Staff-only, non-public).
    """
    meeting = models.ForeignKey(Meeting, on_delete=models.CASCADE, related_name="minutes")
    title = models.CharField(max_length=200)
    minutes_file = models.FileField(upload_to="internal_minutes/%Y/")
    summary = models.TextField(blank=True, default="", help_text="Internal confidential summary of resolutions")
    recorded_by = models.CharField(max_length=100)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-uploaded_at"]

    def __str__(self):
        return f"Minutes: {self.meeting.title} - Recorded by {self.recorded_by}"
