from rest_framework import serializers
from .models import Conversation, Message
from django.contrib.auth import get_user_model

User = get_user_model()

class UserLiteSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "email_id", "user_name")

class ConversationSerializer(serializers.ModelSerializer):
    participants = UserLiteSerializer(many=True, read_only=True)
    participant_ids = serializers.ListField(write_only=True, child=serializers.IntegerField(), required=False)
    assigned_admin = UserLiteSerializer(read_only=True)
    pet_id = serializers.IntegerField(source="pet.pet_id", read_only=True)
    pet_name = serializers.CharField(source="pet.name", read_only=True)

    class Meta:
        model = Conversation
        fields = ("conv_id", "pet_id", "pet_name","participants", "participant_ids", "assigned_admin", "created_at")

    def create(self, validated_data):
        # handle participant_ids write-only field
        participant_ids = self.initial_data.get("participant_ids", [])
        pet_id = self.initial_data.get("pet_id", None)

        conv = Conversation.objects.create()
        if pet_id:
            # set pet if provided
            from django.apps import apps
            Pet = apps.get_model("pets", "Pet")
            try:
                conv.pet = Pet.objects.get(pk=pet_id)
                conv.save()
            except Pet.DoesNotExist:
                pass

        # add participants including the request user (avoid duplicates)
        participants = set(participant_ids)
        request_user = self.context.get("request").user
        if request_user and request_user.is_authenticated:
            participants.add(request_user.id)

        conv.participants.add(*participants)
        return conv

class MessageSerializer(serializers.ModelSerializer):
    sender = UserLiteSerializer(read_only=True)
    conversation_id = serializers.IntegerField(source="conversation.conv_id", read_only=True)

    class Meta:
        model = Message
        fields = ("msg_id", "conversation_id", "sender", "text", "created_at")
