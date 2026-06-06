from django.db import models
from django.conf import settings
from django.utils import timezone

import os


def pet_image_path(instance, filename):
    # pets/<pet_id>/<filename>
    return os.path.join("pets", str(instance.pet_id), filename)

class Pet(models.Model):
    pet_id = models.AutoField(primary_key=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True, blank=True)
    name = models.CharField(max_length=100)
    species = models.CharField(max_length=50)
    breed = models.CharField(max_length=100, blank=True, null=True)
    color = models.CharField(max_length=50, blank=True, null=True)
    location_found = models.CharField(max_length=200, blank=True, null=True)
    health_condition = models.CharField(max_length=200, blank=True, null=True)
    image = models.ImageField(upload_to="pets/", blank=True, null=True)
    status = models.CharField(
        max_length=20,
        choices=[('LOST','Lost'),('FOUND','Found'),('REUNITED','Reunited')],
        default="FOUND"
    )
    details = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def is_adoptable(self):
        from django.utils.timezone import now
        if self.status == "FOUND":
            return (now() - self.created_at).days >= 0
        return False

    def __str__(self):
        return f"{self.name or 'Unnamed'} ({self.species}) - {self.status}"


class Request(models.Model):
    REQUEST_CHOICES = [
        ("REPORT_LOST", "Report Lost"),
        ("REPORT_FOUND", "Report Found"),
        ("CLAIM", "Claim"), 
    ]

    STATUS_CHOICES = [
        ("PENDING", "Pending"),
        ("APPROVED", "Approved"),
        ("REJECTED", "Rejected"),
    ]

    request_id = models.AutoField(primary_key=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="requests")
    pet = models.ForeignKey(Pet, on_delete=models.CASCADE, related_name="requests")
    request_type = models.CharField(max_length=20, choices=REQUEST_CHOICES)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="PENDING")
    request_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.request_type} - {self.status} for Pet {self.pet.pet_id}"


class Adoption(models.Model):
    STATUS_CHOICES = [
        ("PENDING", "Pending"),
        ("APPROVED", "Approved"),
        ("REJECTED", "Rejected"),
    ]

    adoption_id = models.AutoField(primary_key=True)
    pet = models.ForeignKey(Pet, on_delete=models.CASCADE, related_name="adoptions")
    adopter = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="adoptions")
    adoption_date = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="PENDING")

    def __str__(self):
        return f"Adoption of Pet {self.pet.pet_id} by {self.adopter.email} - {self.status}"