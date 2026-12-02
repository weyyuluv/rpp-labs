"""
Представления: CRUD-операции для сущности «Посещение» + список посещений.
Остальные таблицы редактируются в административной части (/admin/).
"""

from django.contrib import messages
from django.db.models import Count, Q
from django.urls import reverse_lazy
from django.views.generic import (CreateView, DeleteView, DetailView, ListView,
                                  TemplateView, UpdateView)

from .forms import VisitForm
from .models import Branch, Client, Employee, ServiceType, Visit


class HomeView(TemplateView):
    """Главная страница со сводной статистикой."""
    template_name = "visits/home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["stats"] = [
            ("Посещения", Visit.objects.count()),
            ("Клиенты", Client.objects.count()),
            ("Отделения", Branch.objects.count()),
            ("Сотрудники", Employee.objects.count()),
            ("Типы обращений", ServiceType.objects.count()),
        ]
        context["popular"] = (ServiceType.objects.annotate(total=Count("visits"))
                              .order_by("-total")[:5])
        return context


class VisitListView(ListView):
    """Read (список): посещения с поиском по ФИО и фильтром по типу обращения."""
    model = Visit
    paginate_by = 10
    template_name = "visits/visit_list.html"

    def get_queryset(self):
        queryset = Visit.objects.select_related("client", "branch", "service_type", "employee")
        query = self.request.GET.get("q", "").strip()
        service_type = self.request.GET.get("service_type", "")
        if query:
            queryset = queryset.filter(Q(client__full_name__icontains=query)
                                       | Q(comment__icontains=query))
        if service_type.isdigit():
            queryset = queryset.filter(service_type_id=service_type)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["service_types"] = ServiceType.objects.all()
        context["q"] = self.request.GET.get("q", "")
        context["selected_type"] = self.request.GET.get("service_type", "")
        return context


class VisitDetailView(DetailView):
    """Read (одна запись): карточка посещения."""
    model = Visit
    template_name = "visits/visit_detail.html"


class VisitCreateView(CreateView):
    """Create: новое посещение."""
    model = Visit
    form_class = VisitForm
    template_name = "visits/visit_form.html"

    def form_valid(self, form):
        messages.success(self.request, "Посещение добавлено.")
        return super().form_valid(form)


class VisitUpdateView(UpdateView):
    """Update: изменение посещения."""
    model = Visit
    form_class = VisitForm
    template_name = "visits/visit_form.html"

    def form_valid(self, form):
        messages.success(self.request, "Изменения сохранены.")
        return super().form_valid(form)


class VisitDeleteView(DeleteView):
    """Delete: удаление посещения с подтверждением."""
    model = Visit
    template_name = "visits/visit_confirm_delete.html"
    success_url = reverse_lazy("visits:visit_list")

    def form_valid(self, form):
        messages.success(self.request, f"Посещение №{self.object.pk} удалено.")
        return super().form_valid(form)
