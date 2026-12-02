"""Маршруты приложения «Посещения банка» (ЛР №8)."""

from django.urls import path

from . import views

app_name = "visits"

urlpatterns = [
    path("", views.HomeView.as_view(), name="home"),
    path("signup/", views.SignUpView.as_view(), name="signup"),
    # Личный кабинет клиента
    path("my/", views.MyVisitsView.as_view(), name="my_visits"),
    path("my/add/", views.MyVisitCreateView.as_view(), name="my_visit_create"),
    path("my/<int:pk>/cancel/", views.MyVisitCancelView.as_view(), name="my_visit_cancel"),
    # Карточка посещения
    path("visits/<int:pk>/", views.VisitDetailView.as_view(), name="visit_detail"),
    # Универсальный CRUD для всех сущностей: visits, clients, passports, branches, ...
    path("manage/<slug:entity>/", views.EntityListView.as_view(), name="entity_list"),
    path("manage/<slug:entity>/add/", views.EntityCreateView.as_view(), name="entity_create"),
    path("manage/<slug:entity>/<int:pk>/edit/", views.EntityUpdateView.as_view(),
         name="entity_update"),
    path("manage/<slug:entity>/<int:pk>/delete/", views.EntityDeleteView.as_view(),
         name="entity_delete"),
]
