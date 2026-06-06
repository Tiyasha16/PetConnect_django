from django.urls import path
from .views import find_or_create_conv_for_pet, ConversationListCreateView, MessageListCreateView, mark_conv_read, assign_admin

urlpatterns = [
    path("conversations/find-or-create/", find_or_create_conv_for_pet, name="conv-find-or-create"),
    path("conversations/", ConversationListCreateView.as_view(), name="convs-list-create"),
    path("conversations/<int:conv_id>/messages/", MessageListCreateView.as_view(), name="conv-messages"),
    path("conversations/<int:conv_id>/mark-read/", mark_conv_read, name="conv-mark-read"),
    path("conversations/<int:conv_id>/assign/", assign_admin, name="conv-assign"),
]
