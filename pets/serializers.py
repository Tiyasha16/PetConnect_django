from rest_framework import serializers
from .models import Pet, Request, Adoption

class PetSerializer(serializers.ModelSerializer):
    is_adoptable = serializers.SerializerMethodField()
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = Pet
        fields = '__all__'

    def get_is_adoptable(self, obj):
        return obj.is_adoptable

    def get_image_url(self, obj):
        request = self.context.get("request")
        if obj.image and request:
            return request.build_absolute_uri(obj.image.url)
        elif obj.image:
            return obj.image.url
        return None
    
class RequestSerializer(serializers.ModelSerializer):
    pet = PetSerializer(read_only=True)
    user_name = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model = Request
        fields = [
            'request_id',
            'user_name',
            'pet',
            'request_type',
            'status',
            'request_date',
        ]


class AdoptionSerializer(serializers.ModelSerializer):
    pet_name = serializers.CharField(source='pet.name', read_only=True)

    class Meta:
        model = Adoption
        fields = ["adoption_id", "pet", "pet_name", "adopter", "adoption_date", "status"]
        read_only_fields = ["status", "adoption_date", "adopter"]