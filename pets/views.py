from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, generics, permissions
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.decorators import api_view, permission_classes
from .models import Pet, Request, Adoption
from .serializers import PetSerializer, RequestSerializer, AdoptionSerializer
from .permissions import IsCustomAdmin
from django.db.models import Q

from notifications.models import Notification
from django.contrib.auth import get_user_model

User = get_user_model()

class AdoptablePetsView(APIView):
    def get(self, request):
        approved_pet_ids = Request.objects.filter(status="APPROVED").values_list("pet_id", flat=True)
        pet_claimed = Request.objects.filter(request_type="CLAIM").values_list("pet_id", flat=True)
        adopted_pet_ids = Adoption.objects.filter(status="APPROVED").values_list("pet_id", flat=True)
        pending_adoption_pet_ids = Adoption.objects.filter(status="PENDING").values_list("pet_id", flat=True)
        pets = Pet.objects.filter(
            pet_id__in=approved_pet_ids
        ).exclude(
            Q(pet_id__in=adopted_pet_ids) |
            Q(pet_id__in=pending_adoption_pet_ids) |
            Q(status="REUNITED") |
            Q(pet_id__in=pet_claimed)
        ).distinct()
        # pets = Pet.objects.filter(status="REUNITED").filter().distinct()
        serializer = PetSerializer(pets, many=True, context={'request': request})
        return Response(serializer.data, status=status.HTTP_200_OK)
    
# found or lost api
class PetCreateView(generics.CreateAPIView):
    queryset = Pet.objects.all()
    serializer_class = PetSerializer
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]

    def perform_create(self, serializer):
        pet = serializer.save(user=self.request.user)
        # check later----------------------------------------------------------------
        req = Request.objects.create(
            user=self.request.user,
            pet=pet,
            request_type="REPORT_FOUND" if pet.status == "FOUND" else "REPORT_LOST",
            status="PENDING"
        )
        # notification feature
        admins = User.objects.filter(user_role='ADMIN')  # or user.role == 'ADMIN' if you have custom field
        for admin in admins:
            Notification.objects.create(
                user=admin,
                title="New Found/Lost request",
                message=f"{self.request.user.email_id} raised {req.request_type} request for {req.pet.name}",
                notif_type="ACTION",
                metadata={"request_id": req.request_id, "pet_id": req.pet.pet_id}
            )

        return pet

# claim api
class PetClaimView(generics.CreateAPIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pet_id):
        try:
            pet = Pet.objects.get(pk=pet_id)
        except Pet.DoesNotExist:
            return Response({"error": "Pet not found."}, status=status.HTTP_404_NOT_FOUND)

        # Prevent duplicate requests
        existing_request = Request.objects.filter(pet=pet, user=request.user).first()
        if existing_request:
            return Response({"message": "You already sent an claim request for this pet."}, status=status.HTTP_400_BAD_REQUEST)

        claim = Request.objects.create(pet=pet, user=request.user, status="PENDING", request_type="CLAIM")
        # notification feature
        admins = User.objects.filter(user_role='ADMIN')  # or user.role == 'ADMIN' if you have custom field
        for admin in admins:
            Notification.objects.create(
                user=admin,
                title="New claim request",
                message=f"{self.request.user.email_id} has claimed {claim.pet.name}",
                notif_type="ACTION",
                metadata={"claim id": claim.request_id, "pet_id": claim.pet.pet_id}
            )
        return Response({"message": "Adoption request sent successfully!"}, status=status.HTTP_201_CREATED)

class RequestCreateView(generics.CreateAPIView):
    queryset = Request.objects.all()
    serializer_class = RequestSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

class AdoptionCreateView(generics.CreateAPIView):
    queryset = Adoption.objects.all()
    serializer_class = AdoptionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(adopter=self.request.user)

class PendingRequestsView(generics.ListAPIView):
    serializer_class = RequestSerializer
    permission_classes = [IsCustomAdmin]

    def get_queryset(self):
        return Request.objects.filter(status="PENDING")

# 🔵 Admin Approve/Reject
@api_view(["POST"])
@permission_classes([IsCustomAdmin])
def approve_request(request, pk):
    try:
        req = Request.objects.get(pk=pk)

        if req.status != "PENDING":
            return Response({"error": "Request already processed."}, status=status.HTTP_400_BAD_REQUEST)

        req.status = "APPROVED"
        req.save()

        pet = req.pet
        if(req.request_type == "CLAIM"):
            pet.status = "REUNITED"
        else:
            pet.status = "FOUND" if req.request_type == "REPORT_FOUND" else "LOST"
        pet.save()
        # notification feature
        Notification.objects.create(
            user=req.user,
            title=f"{pet.status} {req.status}",
            message=f"Your {pet.status} request for {pet.name} is approved.",
            notif_type="INFO",
            metadata={"request_id": req.request_id, "pet_id": req.pet.pet_id}
        )
        return Response({"message": f"Request approved. Pet {pet.name} is now visible on dashboard."})

    except Request.DoesNotExist:
        return Response({"error": "Request not found."}, status=status.HTTP_404_NOT_FOUND)

@api_view(['POST'])
@permission_classes([IsCustomAdmin])
def reject_request(request, pk):
    try:
        req = Request.objects.get(pk=pk)
        req.status = "REJECTED"
        req.save()
        # notification feature
        Notification.objects.create(
            user=req.user,
            title=f"{req.status} {req.status}",
            message=f"Your {req.status} request for {req.pet.name} is rejected.",
            notif_type="INFO",
            metadata={"request_id": req.request_id, "pet_id": req.pet.pet_id}
        )
        return Response({"message": "Request rejected."})
    except Request.DoesNotExist:
        return Response({"error": "Request not found."}, status=status.HTTP_404_NOT_FOUND)

class PetRequestView(generics.CreateAPIView):
    queryset = Request.objects.all()
    serializer_class = RequestSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

class PetReportView(generics.CreateAPIView):
    queryset = Pet.objects.all()
    serializer_class = PetSerializer
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]

    def perform_create(self, serializer):
        # Create pet first
        pet = serializer.save(user=self.request.user)

        # Create associated request
        request_type = self.request.data.get("request_type", "REPORT_FOUND")  # default type
        Request.objects.create(
            user=self.request.user,
            pet=pet,
            request_type=request_type,
            status="PENDING"
        )

class AdminStatsView(APIView):
    permission_classes = [IsCustomAdmin]

    def get(self, request):
        try:
            total_pets = Pet.objects.filter(~Q(status__in=['REUNITED'])).count()
            adoptable_pets = sum(1 for pet in Pet.objects.all() if pet.is_adoptable)
            pending_requests = Request.objects.filter(status='PENDING').count()
            pending_requests += Adoption.objects.filter(status='PENDING').count()

            data = {
                "total_pets": total_pets,
                "adoptable_pets": adoptable_pets,
                "pending_requests": pending_requests,
            }

            return Response(data, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
# ----------------------------
# 1️⃣ USER - Request Adoption
# ----------------------------
class AdoptionRequestView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pet_id):
        try:
            pet = Pet.objects.get(pk=pet_id)
        except Pet.DoesNotExist:
            return Response({"error": "Pet not found."}, status=status.HTTP_404_NOT_FOUND)

        # Prevent duplicate requests
        existing_request = Adoption.objects.filter(pet=pet, adopter=request.user).first()
        if existing_request:
            return Response({"message": "You already sent an adoption request for this pet."}, status=status.HTTP_400_BAD_REQUEST)

        adoption = Adoption.objects.create(pet=pet, adopter=request.user, status="PENDING")
        # notification feature
        admins = User.objects.filter(user_role='ADMIN')  # or user.role == 'ADMIN' if you have custom field
        for admin in admins:
            Notification.objects.create(
                user=admin,
                title="New adoption request",
                message=f"{self.request.user.email_id} requested to adopt {adoption.pet.name}",
                notif_type="ACTION",
                metadata={"adoption_id": adoption.adoption_id, "pet_id": adoption.pet.pet_id}
            )
        return Response({"message": "Adoption request sent successfully!"}, status=status.HTTP_201_CREATED)
    
class AdminAdoptionRequestsView(generics.ListAPIView):
    permission_classes = [IsCustomAdmin]

    def get(self, request):
        adoptions = (
            Adoption.objects
            .filter(status="PENDING")
            .select_related("pet", "adopter")
        )

        data = []
        for adoption in adoptions:
            adopter = adoption.adopter
            adopted_count = Adoption.objects.filter(adopter=adopter, status="APPROVED").count()

            data.append({
                "adoption_id": adoption.adoption_id,
                "user": {
                    "id": adopter.id,
                    "email": adopter.email_id,
                    "username": adopter.user_name,
                    "city": adopter.city,
                    "contact": adopter.contact_no,
                    "total_adopted": adopted_count
                },
                "pet": {
                    "id": adoption.pet.pet_id,
                    "name": adoption.pet.name,
                    "species": adoption.pet.species,
                    "breed": adoption.pet.breed,
                    "color": adoption.pet.color,
                    "status": adoption.pet.status,
                    "image_url": adoption.pet.image.url if adoption.pet.image else None
                },
                "status": adoption.status
            })

        return Response(data)


# ----------------------------
# 3️⃣ ADMIN - Approve / Reject
# ----------------------------
class UpdateAdoptionStatusView(generics.UpdateAPIView):
    def post(self, request, adoption_id):
        print("hi inside--")
        try:
            adoption = Adoption.objects.select_related("pet", "adopter").get(pk=adoption_id)
        except Adoption.DoesNotExist:
            return Response({"error": "Adoption request not found"}, status=status.HTTP_404_NOT_FOUND)

        action = request.data.get("action")

        if action == "APPROVE":
            adoption.status = "APPROVED"
            adoption.save()

            # Optionally, mark the pet as adopted or unavailable
            pet = adoption.pet
            pet.status = "REUNITED"  # or "ADOPTED" if you add that option
            pet.save()
            # notification feature
            Notification.objects.create(
                user=adoption.adopter,
                title=f"Adoption {adoption.status.lower()}",
                message=f"Your adoption request for {adoption.pet.name} was {adoption.status.lower()}.",
                notif_type="INFO",
                metadata={"adoption_id": adoption.adoption_id, "pet_id": adoption.pet.pet_id}
            )

            return Response({"message": "Adoption approved successfully!"}, status=status.HTTP_200_OK)

        elif action == "REJECT":
            adoption.status = "REJECTED"
            adoption.save()
            # notification feature
            Notification.objects.create(
                user=adoption.adopter,
                title=f"Adoption {adoption.status.lower()}",
                message=f"Your adoption request for {adoption.pet.name} was {adoption.status.lower()}.",
                notif_type="INFO",
                metadata={"adoption_id": adoption.adoption_id, "pet_id": adoption.pet.pet_id}
            )
            return Response({"message": "Adoption request rejected."}, status=status.HTTP_200_OK)

        return Response({"error": "Invalid action"}, status=status.HTTP_400_BAD_REQUEST)
    
class MyAdoptionsView(generics.ListAPIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        adoptions = Adoption.objects.filter(adopter=request.user)
        data = []
        for a in adoptions:
            data.append({
                "pet_name": a.pet.name,
                "species": a.pet.species,
                "status": a.status,
                "image_url": a.pet.image.url if a.pet.image else None
            })
        return Response(data)
    
class MyPetsView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        adoptions = Adoption.objects.filter(adopter=request.user)
        claimed = Request.objects.filter(user=request.user, request_type="CLAIM")
        data = []
        for adoption in adoptions:
            pet = adoption.pet
            pet_info = {
                "pet_id": pet.pet_id,
                "name": pet.name,
                "species": pet.species,
                "breed": pet.breed,
                "color": pet.color,
                "status": pet.status,
                "image_url": request.build_absolute_uri(pet.image.url) if pet.image else None,
                "adoption_status": adoption.status,
                "adoption_date": adoption.adoption_date,
            }
            data.append(pet_info)
        for claim in claimed:
            pet = claim.pet
            pet_info = {
                "pet_id": pet.pet_id,
                "name": pet.name,
                "species": pet.species,
                "breed": pet.breed,
                "color": pet.color,
                "status": pet.status,
                "image_url": request.build_absolute_uri(pet.image.url) if pet.image else None,
                "adoption_status": adoption.status,
                "adoption_date": adoption.adoption_date,
            }
            data.append(pet_info)
        return Response(data, status=status.HTTP_200_OK)