import re
import uuid
from io import BytesIO
from allauth.socialaccount.forms import SignupForm as SocialSignupForm

from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from PIL import Image

from .models import MIN_PHOTOS, SIDES


class RegisterForm(forms.Form):
    full_name = forms.CharField(max_length=150, label="Full name")
    phone = forms.CharField(
        max_length=20, label="Phone number", help_text="Format: +998901234567"
    )
    password1 = forms.CharField(widget=forms.PasswordInput, label="Password")
    password2 = forms.CharField(widget=forms.PasswordInput, label="Confirm password")

    def clean_phone(self):
        phone = re.sub(r"[\s\-()+]", "", self.cleaned_data["phone"])
        if not re.fullmatch(r"998\d{9}", phone):
            raise ValidationError("Invalid phone. Example: +998901234567")
        if User.objects.filter(username=phone).exists():
            raise ValidationError("This phone number is already registered.")
        return phone

    def clean(self):
        cleaned = super().clean()
        p1, p2 = cleaned.get("password1"), cleaned.get("password2")
        if p1 and p1 != p2:
            raise ValidationError("Passwords do not match.")
        if p1:
            validate_password(p1)
        return cleaned


class InspectionForm(forms.Form):
    driver = forms.CharField(max_length=100, label="Driver name")
    trailer_number = forms.CharField(max_length=50, label="Trailer number")
    company = forms.CharField(max_length=100, required=False, label="Company")
    message = forms.CharField(
        widget=forms.Textarea(attrs={"rows": 3}), required=False, label="Notes (optional)"
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for i, side in enumerate(SIDES):
            self.fields[f"photo_{i}"] = forms.ImageField(
                required=False,
                label=side,
                widget=forms.ClearableFileInput(
                    attrs={"accept": "image/*", "capture": "environment"}
                ),
            )

    def clean(self):
        cleaned = super().clean()
        if len(self.photos()) < MIN_PHOTOS:
            raise ValidationError(
                f"Please upload at least {MIN_PHOTOS} photos of the trailer sides."
            )
        return cleaned

    def photos(self):
        """Returns [(side_name, file), ...] for uploaded photos only."""
        result = []
        for i, side in enumerate(SIDES):
            f = self.cleaned_data.get(f"photo_{i}")
            if f:
                result.append((side, f))
        return result


def shrink_image(uploaded):
    """Resize phone photos to max 1600px and save as JPEG to save space."""
    img = Image.open(uploaded).convert("RGB")
    img.thumbnail((1600, 1600))
    buf = BytesIO()
    img.save(buf, "JPEG", quality=85, optimize=True)
    return ContentFile(buf.getvalue(), name=f"{uuid.uuid4().hex}.jpg")
class PhoneSocialSignupForm(SocialSignupForm):
    phone = forms.CharField(
        max_length=20,
        label="Telefon raqami",
        help_text="SMS orqali tasdiqlash xabari shu raqamga yuboriladi. Masalan: +998901234567",
    )

    def clean_phone(self):
        phone = re.sub(r"[\s\-()+]", "", self.cleaned_data["phone"])
        if not re.fullmatch(r"998\d{9}", phone):
            raise ValidationError("Telefon formati noto'g'ri. Masalan: +998901234567")
        return phone
