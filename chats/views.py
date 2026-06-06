from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from .models import Conversation, Message
from .serializers import ConversationSerializer, MessageSerializer
from django.contrib.auth import get_user_model
from pets.models import Pet 

User = get_user_model()

class IsParticipantOrAdmin(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        # obj is Conversation
        if request.user.is_authenticated and request.user in obj.participants.all():
            return True
        # allow admin (custom field): if you use user_role bool:
        if getattr(request.user, "user_role", False):
            return True
        return False

# Create or list conversations for current user
class ConversationListCreateView(generics.ListCreateAPIView):
    serializer_class = ConversationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # list all conversations where user is participant or assigned admin
        user = self.request.user
        return Conversation.objects.filter(participants=user).distinct()

    # def perform_create(self, serializer):
    #     serializer.context['request'] = self.request
    #     return serializer.save()

# Messages for a conversation and post new message
class MessageListCreateView(generics.ListCreateAPIView):
    serializer_class = MessageSerializer
    permission_classes = [permissions.IsAuthenticated, IsParticipantOrAdmin]

    def get_queryset(self):
        conv_id = self.kwargs.get("conv_id")
        conv = get_object_or_404(Conversation, conv_id=conv_id)
        self.check_object_permissions(self.request, conv)
        return conv.messages.order_by("created_at")

    def perform_create(self, serializer):
        conv_id = self.kwargs.get("conv_id")
        conv = get_object_or_404(Conversation, conv_id=conv_id)
        self.check_object_permissions(self.request, conv)
        serializer.save(conversation=conv, sender=self.request.user)
        # optionally notify other participants here (push / create Notification objects)

@api_view(["POST"])
@permission_classes([permissions.IsAuthenticated])
def mark_conv_read(request, conv_id):
    conv = get_object_or_404(Conversation, conv_id=conv_id)
    # only participants or admin
    if not (request.user in conv.participants.all() or getattr(request.user, "user_role", False)):
        return Response({"detail":"Forbidden"}, status=403)
    # mark all messages as read by this user
    msgs = conv.messages.exclude(read_by=request.user)
    for m in msgs:
        m.read_by.add(request.user)
    return Response({"ok": True}, status=200)

@api_view(["POST"])
@permission_classes([permissions.IsAuthenticated])
def assign_admin(request, conv_id):
    conv = get_object_or_404(Conversation, conv_id=conv_id)
    # Only allow if request.user is admin (user_role True) or is staff
    if not getattr(request.user, "user_role", False) and not request.user.is_staff:
        return Response({"detail":"Forbidden"}, status=403)
    conv.assigned_admin = request.user
    conv.save()
    return Response({"ok": True, "assigned_to": request.user.email}, status=200)

@api_view(["POST"])
@permission_classes([permissions.IsAuthenticated])
def find_or_create_conv_for_pet(request):
    """
    POST /api/conversations/find-or-create/
    body: {"pet_id": <int>}
    Creates a Conversation with participants: requester, pet owner, admins (user_role=True).
    If a conversation already exists for same participants + pet, return it.
    """
    pet_id = request.data.get("pet_id")
    if not pet_id:
        return Response({"detail": "pet_id required"}, status=status.HTTP_400_BAD_REQUEST)

    pet = get_object_or_404(Pet, pk=pet_id)

    # participants to include: requester + pet owner + admins
    participant_ids = set()
    participant_ids.add(request.user.id)
    if pet.user and getattr(pet.user, "id", None):
        participant_ids.add(pet.user.id)

    # include all admins (you said you mark admins with user_role boolean)
    admins = User.objects.filter(user_role="admin").values_list("id", flat=True)
    for a in admins:
        participant_ids.add(a)

    # Try to find an existing conversation with same pet and same participant set.
    # This is a simple approach — it checks convs with same pet and same participant ids set.
    existing_convs = Conversation.objects.filter(pet=pet_id)
    for conv in existing_convs:
        pids = set(conv.participants.values_list("id", flat=True))
        if pids == participant_ids:
            serializer = ConversationSerializer(conv, context={"request": request})
            return Response(serializer.data, status=status.HTTP_200_OK)

    # Not found -> create
    conv = Conversation.objects.create(pet=pet)
    conv.participants.add(*participant_ids)
    # Optionally assign an admin automatically (pick first admin) — comment out if undesired
    first_admin = User.objects.filter(user_role=True).first()
    if first_admin:
        conv.assigned_admin = first_admin
        conv.save()

    serializer = ConversationSerializer(conv, context={"request": request})
    return Response(serializer.data, status=status.HTTP_201_CREATED)
