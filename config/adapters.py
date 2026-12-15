from allauth.socialaccount.adapter import DefaultSocialAccountAdapter

from inspections.models import Profile


class SocialAccountAdapter(DefaultSocialAccountAdapter):
    def save_user(self, request, sociallogin, form=None):
        user = super().save_user(request, sociallogin, form)

        # Admin tasdiqlamaguncha kira olmaydi
        user.is_active = False
        user.save(update_fields=["is_active"])

        if form and form.cleaned_data.get("phone"):
            Profile.objects.update_or_create(
                user=user, defaults={"phone": form.cleaned_data["phone"]}
            )
        return user