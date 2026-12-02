"""Тесты CRUD-операций для посещений. Запуск: python manage.py test"""

from django.contrib.auth.models import User
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from .models import Branch, Client, Employee, ServiceType, Visit


class VisitCrudTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("load_demo", stdout=open("/dev/null", "w"))

    def test_pages_open(self):
        visit = Visit.objects.first()
        for url in [reverse("visits:home"), reverse("visits:visit_list"),
                    reverse("visits:visit_create"), visit.get_absolute_url(),
                    reverse("visits:visit_update", args=[visit.pk]),
                    reverse("visits:visit_delete", args=[visit.pk])]:
            self.assertEqual(self.client.get(url).status_code, 200, url)

    def test_filter(self):
        service_type = ServiceType.objects.get(name="Консультация")
        response = self.client.get(reverse("visits:visit_list"),
                                   {"service_type": service_type.pk})
        self.assertTrue(all(v.service_type == service_type
                            for v in response.context["object_list"]))

    def test_create_update_delete(self):
        branch = Branch.objects.get(name="Центральное")
        service_type = ServiceType.objects.first()
        data = {"client": Client.objects.first().pk, "branch": branch.pk,
                "service_type": service_type.pk, "employee": "",
                "visit_datetime": "2026-12-01T10:00", "comment": "Тест"}
        count = Visit.objects.count()
        self.client.post(reverse("visits:visit_create"), data)
        self.assertEqual(Visit.objects.count(), count + 1)
        visit = Visit.objects.get(comment="Тест")

        data["comment"] = "Изменено"
        self.client.post(reverse("visits:visit_update", args=[visit.pk]), data)
        visit.refresh_from_db()
        self.assertEqual(visit.comment, "Изменено")

        self.client.post(reverse("visits:visit_delete", args=[visit.pk]))
        self.assertFalse(Visit.objects.filter(pk=visit.pk).exists())

    def test_employee_from_other_branch_rejected(self):
        other = Employee.objects.exclude(branch__name="Центральное").first()
        data = {"client": Client.objects.first().pk,
                "branch": Branch.objects.get(name="Центральное").pk,
                "service_type": other.service_types.first().pk, "employee": other.pk,
                "visit_datetime": "2026-12-01T10:00", "comment": ""}
        response = self.client.post(reverse("visits:visit_create"), data)
        self.assertContains(response, "Сотрудник работает в другом отделении")

    def test_admin_available_for_all_models(self):
        User.objects.create_superuser("admin", "admin@example.com", "admin")
        self.client.login(username="admin", password="admin")
        for model in ["branch", "servicetype", "client", "passport", "employee", "visit"]:
            url = reverse(f"admin:visits_{model}_changelist")
            self.assertEqual(self.client.get(url).status_code, 200, url)
