from django.contrib.auth import views as auth_views
from django.urls import include, path
from django.views.generic import RedirectView, TemplateView

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("accounts/", include("allauth.urls")),
    path("register/", RedirectView.as_view(pattern_name="login"), name="register"),
    path("login/", TemplateView.as_view(template_name="inspections/login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("submit/", views.submit, name="submit"),
    path("inspection/<int:pk>/", views.detail, name="detail"),
    path("photo/<int:pk>/", views.photo_file, name="photo"),
]
