"""
Представления ЛР №8.

1. Универсальные CRUD-представления для ВСЕХ сущностей. Какая сущность
   обрабатывается, определяется параметром <entity> в URL и реестром ENTITIES.
   Доступ проверяется по стандартным правам Django (view/add/change/delete),
   которые назначены ролям в roles.py.
2. Личный кабинет клиента: свои посещения и запись на приём.
3. Регистрация пользователей.
"""

from dataclasses import dataclass, field

from django.contrib import messages
from django.forms import Form
from django.contrib.auth import login
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.db.models import Count, ProtectedError, Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.utils import timezone
from django.views.generic import (CreateView, DeleteView, DetailView, FormView, ListView,
                                  TemplateView, UpdateView)

from .forms import ClientVisitForm, SignUpForm, VisitForm, build_model_form
from .models import Branch, Client, Employee, Passport, ServiceType, Visit


# ---------------------------------------------------------------------------
# Реестр сущностей для универсального CRUD
# ---------------------------------------------------------------------------

@dataclass
class Entity:
    """Описание сущности: модель, поля формы, колонки списка, поля поиска."""
    model: type
    title: str
    fields: list
    columns: list                    # [(заголовок, путь к атрибуту через "__"), ...]
    search: list = field(default_factory=list)
    form_class: type = None
    related: list = field(default_factory=list)   # для select_related

    def get_form_class(self):
        return self.form_class or build_model_form(self.model, self.fields)

    def perm(self, action):
        return f"visits.{action}_{self.model._meta.model_name}"


ENTITIES = {
    "visits": Entity(
        Visit, "Посещения",
        fields=["client", "branch", "service_type", "employee", "visit_datetime", "comment"],
        columns=[("Клиент", "client"), ("Дата и время", "visit_datetime"),
                 ("Тип обращения", "service_type"), ("Отделение", "branch"),
                 ("Сотрудник", "employee__full_name")],
        search=["client__full_name", "comment", "service_type__name"],
        form_class=VisitForm, related=["client", "branch", "service_type", "employee"]),
    "clients": Entity(
        Client, "Клиенты",
        fields=["full_name", "phone", "email", "birth_date"],
        columns=[("ФИО", "full_name"), ("Телефон", "phone"), ("E-mail", "email"),
                 ("Дата рождения", "birth_date"), ("Учётная запись", "user")],
        search=["full_name", "phone", "email"], related=["user"]),
    "passports": Entity(
        Passport, "Паспорта",
        fields=["client", "series", "number", "issued_by", "issue_date"],
        columns=[("Клиент", "client"), ("Серия", "series"), ("Номер", "number"),
                 ("Кем выдан", "issued_by"), ("Дата выдачи", "issue_date")],
        search=["client__full_name", "number"], related=["client"]),
    "branches": Entity(
        Branch, "Отделения",
        fields=["name", "address", "phone"],
        columns=[("Название", "name"), ("Адрес", "address"), ("Телефон", "phone")],
        search=["name", "address"]),
    "employees": Entity(
        Employee, "Сотрудники",
        fields=["full_name", "position", "branch", "service_types"],
        columns=[("ФИО", "full_name"), ("Должность", "position"), ("Отделение", "branch"),
                 ("Обслуживает", "service_types")],
        search=["full_name", "position"], related=["branch"]),
    "service-types": Entity(
        ServiceType, "Типы обращений",
        fields=["name", "description", "avg_duration"],
        columns=[("Название", "name"), ("Описание", "description"),
                 ("Длительность, мин", "avg_duration")],
        search=["name"]),
}


def resolve(obj, path):
    """Значение атрибута по пути вида 'employee__full_name' для вывода в таблице."""
    for part in path.split("__"):
        if obj is None:
            return "—"
        obj = getattr(obj, part)
    if obj is None or obj == "":
        return "—"
    if hasattr(obj, "all"):                       # связь многие-ко-многим
        return ", ".join(str(item) for item in obj.all()) or "—"
    if hasattr(obj, "hour") and hasattr(obj, "tzinfo"):
        return f"{timezone.localtime(obj):%d.%m.%Y %H:%M}"
    if hasattr(obj, "strftime"):
        return f"{obj:%d.%m.%Y}"
    return obj


class EntityMixin(LoginRequiredMixin, PermissionRequiredMixin):
    """Определяет сущность по URL и проверяет право на действие self.action."""
    action = "view"
    template_name = None

    def dispatch(self, request, *args, **kwargs):
        self.entity = ENTITIES.get(kwargs["entity"])
        if self.entity is None:
            raise Http404("Неизвестная сущность")
        self.model = self.entity.model
        return super().dispatch(request, *args, **kwargs)

    def get_permission_required(self):
        return [self.entity.perm(self.action)]

    def get_queryset(self):
        return self.model.objects.select_related(*self.entity.related)

    def get_form_class(self):
        return self.entity.get_form_class()

    def get_success_url(self):
        return reverse("visits:entity_list", args=[self.kwargs["entity"]])

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        context.update(entity=self.entity, entity_slug=self.kwargs["entity"],
                       can_add=user.has_perm(self.entity.perm("add")),
                       can_change=user.has_perm(self.entity.perm("change")),
                       can_delete=user.has_perm(self.entity.perm("delete")))
        return context


class EntityListView(EntityMixin, ListView):
    """Список записей любой сущности с поиском и постраничным выводом."""
    paginate_by = 15
    template_name = "visits/entity_list.html"

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.model is Employee:
            queryset = queryset.prefetch_related("service_types")
        query = self.request.GET.get("q", "").strip()
        if query and self.entity.search:
            condition = Q()
            for name in self.entity.search:
                condition |= Q(**{f"{name}__icontains": query})
            queryset = queryset.filter(condition)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["headers"] = [title for title, _ in self.entity.columns]
        context["rows"] = [(obj, [resolve(obj, path) for _, path in self.entity.columns])
                           for obj in context["object_list"]]
        context["q"] = self.request.GET.get("q", "")
        return context


class EntityCreateView(EntityMixin, CreateView):
    action = "add"
    template_name = "visits/entity_form.html"

    def form_valid(self, form):
        messages.success(self.request, "Запись добавлена.")
        return super().form_valid(form)


class EntityUpdateView(EntityMixin, UpdateView):
    action = "change"
    template_name = "visits/entity_form.html"

    def form_valid(self, form):
        messages.success(self.request, "Изменения сохранены.")
        return super().form_valid(form)


class EntityDeleteView(EntityMixin, DeleteView):
    action = "delete"
    template_name = "visits/entity_confirm_delete.html"

    def get_form_class(self):
        # Для удаления нужна пустая форма подтверждения, а не форма модели
        return Form

    def form_valid(self, form):
        try:
            response = super().form_valid(form)
        except ProtectedError:
            messages.error(self.request, "Запись нельзя удалить: на неё ссылаются другие записи.")
            return redirect(self.get_success_url())
        messages.success(self.request, "Запись удалена.")
        return response


class VisitDetailView(LoginRequiredMixin, DetailView):
    """Карточка посещения: сотрудникам - любые, клиенту - только свои."""
    model = Visit
    template_name = "visits/visit_detail.html"

    def get_queryset(self):
        user = self.request.user
        queryset = Visit.objects.select_related("client", "branch", "service_type", "employee")
        if user.has_perm("visits.view_visit"):
            return queryset
        return queryset.filter(client__user=user)


# ---------------------------------------------------------------------------
# Главная страница, регистрация, личный кабинет клиента
# ---------------------------------------------------------------------------

class HomeView(TemplateView):
    template_name = "visits/home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        context["sections"] = [(slug, e.title, e.model.objects.count())
                               for slug, e in ENTITIES.items()
                               if user.has_perm(e.perm("view"))]
        context["branches"] = Branch.objects.all()
        context["popular"] = (ServiceType.objects.annotate(total=Count("visits"))
                              .order_by("-total")[:5])
        return context


class SignUpView(FormView):
    """Регистрация нового пользователя с ролью «Клиент»."""
    form_class = SignUpForm
    template_name = "registration/signup.html"

    def form_valid(self, form):
        user = form.save()
        login(self.request, user)
        messages.success(self.request, "Регистрация прошла успешно. Добро пожаловать!")
        return redirect("visits:my_visits")


class ClientRequiredMixin(LoginRequiredMixin):
    """Доступ только для пользователей, связанных с карточкой клиента."""

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            self.client_profile = Client.objects.filter(user=request.user).first()
            if self.client_profile is None:
                messages.error(request, "Раздел доступен только клиентам банка.")
                return redirect("visits:home")
        return super().dispatch(request, *args, **kwargs)


class MyVisitsView(ClientRequiredMixin, ListView):
    """Личный кабинет: посещения текущего клиента."""
    template_name = "visits/my_visits.html"

    def get_queryset(self):
        return (Visit.objects.filter(client=self.client_profile)
                .select_related("branch", "service_type", "employee"))

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["client"] = self.client_profile
        context["now"] = timezone.now()
        return context


class MyVisitCreateView(ClientRequiredMixin, CreateView):
    """Запись клиента на приём."""
    form_class = ClientVisitForm
    template_name = "visits/my_visit_form.html"
    success_url = reverse_lazy("visits:my_visits")

    def form_valid(self, form):
        form.instance.client = self.client_profile
        messages.success(self.request, "Вы записаны на приём.")
        return super().form_valid(form)


class MyVisitCancelView(ClientRequiredMixin, DeleteView):
    """Отмена клиентом своей будущей записи."""
    template_name = "visits/entity_confirm_delete.html"
    success_url = reverse_lazy("visits:my_visits")

    def get_object(self, queryset=None):
        return get_object_or_404(Visit, pk=self.kwargs["pk"], client=self.client_profile,
                                 visit_datetime__gt=timezone.now())

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["cancel_url"] = reverse("visits:my_visits")
        return context

    def form_valid(self, form):
        messages.success(self.request, "Запись отменена.")
        return super().form_valid(form)
