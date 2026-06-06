from rest_framework import serializers
from .models import User

class LoginSerializer(serializers.Serializer):
    email_id = serializers.EmailField()
    passkey = serializers.CharField(write_only=True)

class RegisterSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["email_id", "user_name", "city", "contact_no", "passkey", "user_role", "gender"]
        extra_kwargs = {"passkey": {"write_only": True}}
 
    def create(self, validated_data):
        user = User(
            email_id=validated_data["email_id"],
            user_name=validated_data["user_name"],
            city=validated_data["city"],
            contact_no=validated_data["contact_no"],
            user_role=validated_data["user_role"],
            gender=validated_data["gender"],
        )
        user.set_password(validated_data["passkey"])  # hash password
        user.save()
        return user
    
class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "user_name", "email_id", "city", "contact_no", "user_role", "gender"]