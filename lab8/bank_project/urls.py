"""Корневые маршруты проекта."""

from django.contrib import admin
from django.urls import include, path

admin.site.site_header = "Банк: администрирование"
admin.site.site_title = "Банк"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("django.contrib.auth.urls")),   # вход, выход, смена пароля
    path("", include("visits.urls")),
]
