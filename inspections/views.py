from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render

from .forms import InspectionForm, RegisterForm, shrink_image
from .models import Inspection, InspectionPhoto


def home(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    return redirect("login")


def register(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = User.objects.create_user(
            username=form.cleaned_data["phone"],
            password=form.cleaned_data["password1"],
            first_name=form.cleaned_data["full_name"],
            is_active=False,  # stays locked until the admin approves
        )
        return render(request, "inspections/pending.html", {"new_user": user})
    return render(request, "inspections/register.html", {"form": form})


@login_required
def dashboard(request):
    inspections = Inspection.objects.filter(owner=request.user).prefetch_related("photos")
    return render(request, "inspections/dashboard.html", {"inspections": inspections})


@login_required
def submit(request):
    form = InspectionForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        data = form.cleaned_data
        ins = Inspection.objects.create(
            owner=request.user,
            driver=data["driver"],
            trailer_number=data["trailer_number"],
            company=data.get("company", ""),
            message=data.get("message", ""),
        )
        for side, f in form.photos():
            photo = InspectionPhoto(inspection=ins, side=side)
            photo.image.save(f"{ins.pk}_{side}.jpg", shrink_image(f), save=False)
            photo.save()
        messages.success(
    request,
    f"Success! Your inspection and {len(form.photos())} photos were uploaded successfully.",
)
        return redirect("detail", pk=ins.pk)
    return render(request, "inspections/submit.html", {"form": form})


@login_required
def detail(request, pk):
    ins = get_object_or_404(Inspection, pk=pk, owner=request.user)
    return render(request, "inspections/detail.html", {"ins": ins})


@login_required
def photo_file(request, pk):
    """Only the owner or staff can view a photo."""
    photo = get_object_or_404(InspectionPhoto.objects.select_related("inspection"), pk=pk)
    if photo.inspection.owner != request.user and not request.user.is_staff:
        raise Http404
    return FileResponse(photo.image.open("rb"))
