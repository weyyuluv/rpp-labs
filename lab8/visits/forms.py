"""Формы приложения «Посещения банка» (ЛР №8)."""

from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import Group, User
from django.db import models, transaction
from django.utils import timezone

from .models import Client, Visit, phone_validator
from .roles import CLIENT


def _formfield(field, **kwargs):
    """Подбор удобных HTML-виджетов для полей разных типов."""
    if isinstance(field, models.DateTimeField):
        kwargs["widget"] = forms.DateTimeInput(attrs={"type": "datetime-local"},
                                               format="%Y-%m-%dT%H:%M")
    elif isinstance(field, models.DateField):
        kwargs["widget"] = forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d")
    elif isinstance(field, models.ManyToManyField):
        kwargs["widget"] = forms.CheckboxSelectMultiple
    elif isinstance(field, models.TextField):
        kwargs["widget"] = forms.Textarea(attrs={"rows": 3})
    return field.formfield(**kwargs)


def build_model_form(model, fields):
    """Создаёт ModelForm для любой модели с едиными виджетами."""
    return forms.modelform_factory(model, fields=fields, formfield_callback=_formfield)


class VisitForm(forms.ModelForm):
    """Форма посещения для сотрудников банка с проверкой согласованности данных."""

    class Meta:
        model = Visit
        fields = ["client", "branch", "service_type", "employee", "visit_datetime", "comment"]
        formfield_callback = _formfield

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


class ClientVisitForm(forms.ModelForm):
    """Запись клиента на приём: клиент подставляется автоматически."""

    class Meta:
        model = Visit
        fields = ["branch", "service_type", "visit_datetime", "comment"]
        formfield_callback = _formfield
        labels = {"comment": "Цель визита (необязательно)"}

    def clean_visit_datetime(self):
        moment = self.cleaned_data["visit_datetime"]
        if moment <= timezone.now():
            raise forms.ValidationError("Записаться можно только на будущее время.")
        return moment


class SignUpForm(UserCreationForm):
    """Регистрация клиента: учётная запись + карточка клиента + роль «Клиент»."""
    full_name = forms.CharField(label="ФИО", max_length=150)
    phone = forms.CharField(label="Телефон", max_length=20, validators=[phone_validator])
    email = forms.EmailField(label="E-mail", required=False)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ["username"]

    @transaction.atomic
    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        user.save()
        user.groups.add(Group.objects.get(name=CLIENT))
        Client.objects.create(user=user, full_name=" ".join(self.cleaned_data["full_name"].split()),
                              phone=self.cleaned_data["phone"], email=user.email)
        return user
