from django.urls import path
from .views import NotificationListView, NotificationMarkReadView, NotificationMarkAllReadView

urlpatterns = [
    path("", NotificationListView.as_view(), name="notifications-list"),  # GET
    path("mark-read/<int:pk>/", NotificationMarkReadView.as_view(), name="notification-mark-read"),  # POST
    path("mark-all-read/", NotificationMarkAllReadView.as_view(), name="notifications-mark-all"),  # POST
]
