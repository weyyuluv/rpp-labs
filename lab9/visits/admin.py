"""Административная часть: редактирование всех таблиц предметной области."""

from django.contrib import admin

from .models import Branch, Client, Employee, Passport, ServiceType, Visit


class PassportInline(admin.StackedInline):
    """Паспорт редактируется прямо на странице клиента (связь 1-к-1)."""
    model = Passport
    can_delete = True
    extra = 0


class EmployeeInline(admin.TabularInline):
    """Сотрудники отображаются на странице отделения (связь 1-ко-многим)."""
    model = Employee
    fields = ["full_name", "position"]
    extra = 0


@admin.register(Branch)
class BranchAdmin(admin.ModelAdmin):
    list_display = ["name", "address", "phone"]
    search_fields = ["name", "address"]
    inlines = [EmployeeInline]


@admin.register(ServiceType)
class ServiceTypeAdmin(admin.ModelAdmin):
    list_display = ["name", "avg_duration"]
    search_fields = ["name"]


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ["full_name", "phone", "email", "birth_date"]
    search_fields = ["full_name", "phone", "email"]
    inlines = [PassportInline]


@admin.register(Passport)
class PassportAdmin(admin.ModelAdmin):
    list_display = ["client", "series", "number", "issue_date"]
    search_fields = ["client__full_name", "number"]


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ["full_name", "position", "branch"]
    list_filter = ["branch", "service_types"]
    search_fields = ["full_name"]
    filter_horizontal = ["service_types"]     # удобный выбор для связи многие-ко-многим


@admin.register(Visit)
class VisitAdmin(admin.ModelAdmin):
    list_display = ["id", "client", "visit_datetime", "service_type", "branch", "employee"]
    list_filter = ["service_type", "branch", "visit_datetime"]
    search_fields = ["client__full_name", "comment"]
    date_hierarchy = "visit_datetime"
    autocomplete_fields = ["client"]
