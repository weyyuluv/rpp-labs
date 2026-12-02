"""
Команда заполнения БД демонстрационными данными:
    python manage.py load_demo
Посещения берутся из CSV-файла ЛР №3 (demo_visits.csv).
"""

import csv
from datetime import date, datetime, timedelta
from pathlib import Path

from django.contrib.auth.models import Group, User
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from visits.models import Branch, Client, Employee, Passport, ServiceType, Visit
from visits.roles import CLIENT, MANAGER, OPERATOR, setup_roles

# Демонстрационные пользователи: (логин, пароль, роль)
DEMO_USERS = [
    ("manager", "Manager123!", MANAGER),
    ("operator", "Operator123!", OPERATOR),
    ("client", "Client123!", CLIENT),
]

CSV_PATH = Path(__file__).with_name("demo_visits.csv")


class Command(BaseCommand):
    help = "Заполняет базу данных демонстрационными данными"

    @transaction.atomic
    def handle(self, *args, **options):
        if Visit.objects.exists():
            self.stdout.write("Данные уже загружены - пропуск.")
            return

        central = Branch.objects.create(name="Центральное", address="г. Ульяновск, ул. Гончарова, 1",
                                        phone="+7 8422 11-22-33")
        north = Branch.objects.create(name="Северное", address="г. Ульяновск, пр. Ульяновский, 12",
                                      phone="+7 8422 44-55-66")

        with open(CSV_PATH, encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f, delimiter=";"))

        types = {name: ServiceType.objects.create(name=name)
                 for name in sorted({r["visit_type"] for r in rows})}
        all_types = list(types.values())

        employees = [
            Employee.objects.create(full_name="Орлова Наталья Викторовна",
                                    position="Операционист", branch=central),
            Employee.objects.create(full_name="Захаров Игорь Семёнович",
                                    position="Кредитный специалист", branch=central),
            Employee.objects.create(full_name="Белова Ирина Андреевна",
                                    position="Операционист", branch=north),
            Employee.objects.create(full_name="Тихонов Максим Олегович",
                                    position="Менеджер по вкладам", branch=north),
        ]
        # Связь многие-ко-многим: какие обращения обслуживает сотрудник
        for i, employee in enumerate(employees):
            employee.service_types.set(all_types[i % 2::2] if i % 2 else all_types)

        for i, row in enumerate(rows):
            client, created = Client.objects.get_or_create(
                full_name=row["fio"], defaults={"phone": f"+7 900 000-00-{i:02d}"})
            if created:
                Passport.objects.create(client=client, series=f"73{i:02d}",
                                        number=f"{100000 + i * 37:06d}",
                                        issued_by="УМВД России по Ульяновской области",
                                        issue_date=date(2015, 1, 1 + i))
            branch = central if i % 2 == 0 else north
            service_type = types[row["visit_type"]]
            employee = (Employee.objects.filter(branch=branch, service_types=service_type)
                        .first())
            moment = datetime.strptime(row["visit_datetime"], "%Y-%m-%d %H:%M")
            Visit.objects.create(client=client, branch=branch, service_type=service_type,
                                 employee=employee,
                                 visit_datetime=timezone.make_aware(moment))
        self.stdout.write(self.style.SUCCESS(f"Загружено посещений: {len(rows)}"))
        self.create_users(central)

    def create_users(self, branch):
        """Пользователи с разными ролями; клиент связывается с карточкой клиента."""
        setup_roles()
        for username, password, role in DEMO_USERS:
            user = User.objects.create_user(username, password=password)
            user.groups.add(Group.objects.get(name=role))
            self.stdout.write(f"  пользователь {username} / {password} - роль «{role}»")
        admin = User.objects.create_superuser("admin", password="Admin123!")
        self.stdout.write(f"  пользователь {admin.username} / Admin123! - суперпользователь")

        client = Client.objects.get(full_name="Иванов Иван Иванович")
        client.user = User.objects.get(username="client")
        client.save()
        # Будущая запись клиента, чтобы в личном кабинете была доступна отмена
        Visit.objects.create(client=client, branch=branch,
                             service_type=ServiceType.objects.get(name="Консультация"),
                             visit_datetime=timezone.now() + timedelta(days=3),
                             comment="Запись через личный кабинет")
