from rest_framework.views import APIView
from .serializers import LoginSerializer,RegisterSerializer
from rest_framework.response import Response
from rest_framework import status
from .models import User
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.permissions import IsAuthenticated
from .serializers import ProfileSerializer
from django.conf import settings



class RegisterView(APIView):
    def post(self,request):
        data = request.data.copy()

        is_admin = data.get("is_admin", "")
        admin_code = data.get("admin_code", "")
        if is_admin in [True, "true", "True", "1"]:  # handle frontend sending string/bool
            if admin_code != settings.ADMIN_SECRET_CODE:
                return Response({"error": "Invalid Admin Code"}, status=status.HTTP_403_FORBIDDEN)
            # If admin code is correct → mark as staff/superuser
            print("admin checked")
            data["user_role"] = "admin"
        else:
            data["user_role"] = "user"

        serializer = RegisterSerializer(data = data)
        if serializer.is_valid() :
            serializer.save()
            return Response({"message": "User registered successfully"}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
class ProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        serializer = ProfileSerializer(user)
        return Response(serializer.data)
    
class LoginView(APIView):
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            email = serializer.validated_data["email_id"]
            password = serializer.validated_data["passkey"]
 
            try:
                user = User.objects.get(email_id=email)
            except User.DoesNotExist:
                return Response({"error": "Invalid email or password"}, status=status.HTTP_400_BAD_REQUEST)
 
            if user.check_password(password):
                refresh = RefreshToken.for_user(user)
                return Response({
                    "message": "Login successful",
                    "refresh": str(refresh),
                    "access": str(refresh.access_token),
                }, status=status.HTTP_200_OK)
            else:
                return Response({"error": "Invalid email or password"}, status=status.HTTP_400_BAD_REQUEST)
 
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)