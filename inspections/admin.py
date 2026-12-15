from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User
from django.urls import reverse
from django.utils.html import format_html

from .models import Inspection, InspectionPhoto, Profile
from .sms import send_sms

admin.site.unregister(User)


@admin.action(description="Approve selected users and send SMS")
def approve_users(modeladmin, request, queryset):
    approved = 0
    no_phone = 0
    for user in queryset.filter(is_active=False):
        user.is_active = True
        user.save(update_fields=["is_active"])
        approved += 1
        profile = Profile.objects.filter(user=user).first()
        if profile and profile.phone:
            send_sms(
                profile.phone,
                f"{user.first_name or 'Hello'}, your account has been approved. You can now log in.",
            )
        else:
            no_phone += 1
    message = f"{approved} user(s) approved."
    if no_phone:
        message += f" {no_phone} without phone number: no SMS sent."
    modeladmin.message_user(request, message)


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ("username", "first_name", "is_active", "is_staff", "date_joined")
    list_filter = ("is_active", "is_staff")
    search_fields = ("username", "first_name", "email")
    actions = [approve_users]


class PhotoInline(admin.TabularInline):
    model = InspectionPhoto
    extra = 0
    fields = ("side", "image", "preview", "uploaded_at")
    readonly_fields = ("uploaded_at", "preview")

    def preview(self, obj):
        if not obj.pk or not obj.image:
            return "-"
        url = reverse("photo", args=[obj.pk])
        return format_html(
            '<a href="{}" target="_blank"><img src="{}" style="height:120px;border-radius:8px"></a>',
            url,
            url,
        )

    preview.short_description = "Rasm"


@admin.register(Inspection)
class InspectionAdmin(admin.ModelAdmin):
    list_display = ("trailer_number", "driver", "company", "owner", "status", "created_at")
    list_filter = ("status", "company", "created_at")
    search_fields = ("trailer_number", "driver", "company", "owner__username")
    list_editable = ("status",)
    inlines = [PhotoInline]