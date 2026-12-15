from django.conf import settings
from django.db import models

# Photos are taken for each side of the trailer, in this order
SIDES = [
    "Front",
    "Back",
    "Left side",
    "Right side",
    "Roof",
    "Door",
    "Chassis",
    "Interior",
    "Extra",
]
MIN_PHOTOS = 8


class Inspection(models.Model):
    class Status(models.TextChoices):
        NEW = "new", "New"
        REVIEW = "review", "In review"
        DONE = "done", "Approved"
        REJECTED = "rejected", "Rejected"

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="inspections"
    )
    driver = models.CharField("Driver name", max_length=100)
    trailer_number = models.CharField("Trailer number", max_length=50)
    company = models.CharField("Company", max_length=100, blank=True)
    message = models.TextField("Notes", blank=True)
    status = models.CharField(
        "Status", max_length=20, choices=Status.choices, default=Status.NEW
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "PTI inspection"
        verbose_name_plural = "PTI inspections"

    def __str__(self):
        return f"{self.trailer_number} - {self.driver} ({self.created_at:%d.%m.%Y})"


class InspectionPhoto(models.Model):
    inspection = models.ForeignKey(
        Inspection, on_delete=models.CASCADE, related_name="photos"
    )
    side = models.CharField(max_length=50)
    image = models.ImageField(upload_to="inspections/%Y/%m/")
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return f"{self.inspection_id} - {self.side}"

class Profile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile"
    )
    phone = models.CharField("Telefon", max_length=20, blank=True)

    def __str__(self):
        return f"{self.user} - {self.phone}"