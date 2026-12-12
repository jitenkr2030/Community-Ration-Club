from django.contrib import admin
from django.urls import path, include
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from core.views import RegisterView, MeView, HealthView
urlpatterns = [
 path("admin/", admin.site.urls),
 path("api/v1/health/", HealthView.as_view()),
 path("api/v1/auth/register/", RegisterView.as_view()),
 path("api/v1/auth/token/", TokenObtainPairView.as_view()),
 path("api/v1/auth/token/refresh/", TokenRefreshView.as_view()),
 path("api/v1/auth/me/", MeView.as_view()),
 path("api/v1/", include("core.urls")),
]
