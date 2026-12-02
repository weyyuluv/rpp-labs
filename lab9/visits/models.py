"""
Модели предметной области «История посещений банка» (ЛР №7, вариант 7).

Таблицы (6 шт., приведены к 3НФ - каждый факт хранится в одном месте,
неключевые поля зависят только от первичного ключа):
    Branch      - отделения банка
    ServiceType - типы обращений (справочник)
    Client      - клиенты
    Passport    - паспортные данные клиента       (one-to-one  с Client)
    Employee    - сотрудники отделений            (one-to-many: Branch -> Employee,
                                                   many-to-many: Employee <-> ServiceType)
    Visit       - посещения банка                 (one-to-many: Client/Branch/
                                                   Employee/ServiceType -> Visit)
"""

from django.conf import settings
from django.core.validators import RegexValidator
from django.db import models
from django.urls import reverse
from django.utils import timezone

phone_validator = RegexValidator(r"^\+?[0-9\-\s()]{10,20}$",
                                 "Телефон должен содержать от 10 цифр")


class Branch(models.Model):
    """Отделение банка."""
    name = models.CharField("Название", max_length=100, unique=True)
    address = models.CharField("Адрес", max_length=255)
    phone = models.CharField("Телефон", max_length=20, blank=True,
                             validators=[phone_validator])

    class Meta:
        verbose_name = "Отделение"
        verbose_name_plural = "Отделения"
        ordering = ["name"]

    def __str__(self):
        return self.name


class ServiceType(models.Model):
    """Тип обращения клиента (справочник)."""
    name = models.CharField("Название", max_length=100, unique=True)
    description = models.TextField("Описание", blank=True)
    avg_duration = models.PositiveIntegerField("Средняя длительность, мин", default=15)

    class Meta:
        verbose_name = "Тип обращения"
        verbose_name_plural = "Типы обращений"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Client(models.Model):
    """Клиент банка. Может быть связан с учётной записью пользователя (роль «Клиент»)."""
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
                                null=True, blank=True, related_name="client_profile",
                                verbose_name="Учётная запись")
    full_name = models.CharField("ФИО", max_length=150)
    phone = models.CharField("Телефон", max_length=20, validators=[phone_validator])
    email = models.EmailField("E-mail", blank=True)
    birth_date = models.DateField("Дата рождения", null=True, blank=True)

    class Meta:
        verbose_name = "Клиент"
        verbose_name_plural = "Клиенты"
        ordering = ["full_name"]

    def __str__(self):
        return self.full_name


class Passport(models.Model):
    """Паспорт клиента. Связь один-к-одному с клиентом."""
    client = models.OneToOneField(Client, on_delete=models.CASCADE,
                                  related_name="passport", verbose_name="Клиент")
    series = models.CharField("Серия", max_length=4,
                              validators=[RegexValidator(r"^\d{4}$", "4 цифры")])
    number = models.CharField("Номер", max_length=6,
                              validators=[RegexValidator(r"^\d{6}$", "6 цифр")])
    issued_by = models.CharField("Кем выдан", max_length=255)
    issue_date = models.DateField("Дата выдачи")

    class Meta:
        verbose_name = "Паспорт"
        verbose_name_plural = "Паспорта"
        constraints = [models.UniqueConstraint(fields=["series", "number"],
                                               name="unique_passport")]

    def __str__(self):
        return f"{self.series} {self.number}"


class Employee(models.Model):
    """Сотрудник отделения. Может обслуживать несколько типов обращений."""
    full_name = models.CharField("ФИО", max_length=150)
    position = models.CharField("Должность", max_length=100)
    branch = models.ForeignKey(Branch, on_delete=models.PROTECT,
                               related_name="employees", verbose_name="Отделение")
    service_types = models.ManyToManyField(ServiceType, related_name="employees",
                                           blank=True, verbose_name="Обслуживает обращения")

    class Meta:
        verbose_name = "Сотрудник"
        verbose_name_plural = "Сотрудники"
        ordering = ["full_name"]

    def __str__(self):
        return f"{self.full_name} ({self.position})"


class Visit(models.Model):
    """Посещение банка: №, клиент (ФИО), дата и время, тип обращения."""
    client = models.ForeignKey(Client, on_delete=models.CASCADE,
                               related_name="visits", verbose_name="Клиент")
    branch = models.ForeignKey(Branch, on_delete=models.PROTECT,
                               related_name="visits", verbose_name="Отделение")
    service_type = models.ForeignKey(ServiceType, on_delete=models.PROTECT,
                                     related_name="visits", verbose_name="Тип обращения")
    employee = models.ForeignKey(Employee, on_delete=models.SET_NULL, null=True,
                                 blank=True, related_name="visits",
                                 verbose_name="Принявший сотрудник")
    visit_datetime = models.DateTimeField("Дата и время")
    comment = models.TextField("Комментарий", blank=True)

    class Meta:
        verbose_name = "Посещение"
        verbose_name_plural = "Посещения"
        ordering = ["-visit_datetime"]

    def __str__(self):
        local = timezone.localtime(self.visit_datetime)
        return f"№{self.pk}: {self.client} — {self.service_type} ({local:%d.%m.%Y %H:%M})"

    def get_absolute_url(self):
        return reverse("visits:visit_detail", args=[self.pk])
