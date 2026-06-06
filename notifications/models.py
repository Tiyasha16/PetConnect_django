# notifications/models.py (or pets/models.py if you prefer)
from django.db import models
from django.conf import settings
from django.utils import timezone

class Notification(models.Model):
    NOTIF_TYPES = [
        ("INFO","Info"),
        ("WARNING","Warning"),
        ("SUCCESS","Success"),
        ("ACTION","Action"),
    ]

    id = models.AutoField(primary_key=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notifications")
    title = models.CharField(max_length=200)
    message = models.TextField(blank=True)
    notif_type = models.CharField(max_length=20, choices=NOTIF_TYPES, default="INFO")
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(default=timezone.now)
    metadata = models.JSONField(blank=True, null=True)  # store related ids, link, etc.

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user} - {self.title} ({'read' if self.is_read else 'unread'})"
