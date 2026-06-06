from django.db import models
from django.conf import settings
from django.utils import timezone

class Conversation(models.Model):
    """
    Conversation between two or more users. Optional pet context.
    """
    conv_id = models.AutoField(primary_key=True)
    pet = models.ForeignKey("pets.Pet", null=True, blank=True, on_delete=models.CASCADE)  # optional link to pet
    participants = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name="conversations")
    assigned_admin = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                                       on_delete=models.SET_NULL, related_name="assigned_conversations")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Conv {self.conv_id} (pet={self.pet_id})"


class Message(models.Model):
    """
    Single message inside a conversation.
    `read_by` is M2M to know which participants have read it.
    """
    msg_id = models.AutoField(primary_key=True)
    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name="messages")
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="sent_messages")
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    read_by = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name="read_messages", blank=True)

    def __str__(self):
        return f"Msg {self.msg_id} conv {self.conversation_id} from {self.sender_id}"