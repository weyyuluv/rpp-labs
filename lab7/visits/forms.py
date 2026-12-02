"""Формы приложения «Посещения банка»."""

from django import forms

from .models import Visit


class VisitForm(forms.ModelForm):
    """Форма создания/изменения посещения с проверкой согласованности данных."""

    class Meta:
        model = Visit
        fields = ["client", "branch", "service_type", "employee", "visit_datetime", "comment"]
        widgets = {
            "visit_datetime": forms.DateTimeInput(attrs={"type": "datetime-local"},
                                                  format="%Y-%m-%dT%H:%M"),
            "comment": forms.Textarea(attrs={"rows": 3}),
        }

    def clean(self):
        """Сотрудник должен работать в выбранном отделении и обслуживать этот тип обращения."""
        data = super().clean()
        employee = data.get("employee")
        branch = data.get("branch")
        service_type = data.get("service_type")
        if employee and branch and employee.branch_id != branch.pk:
            self.add_error("employee", "Сотрудник работает в другом отделении.")
        if (employee and service_type
                and not employee.service_types.filter(pk=service_type.pk).exists()):
            self.add_error("employee", "Сотрудник не обслуживает этот тип обращения.")
        return data
