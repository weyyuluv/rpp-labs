"""Тесты ЛР №8: CRUD для всех сущностей, роли, регистрация. Запуск: python manage.py test"""

from datetime import timedelta

from django.contrib.auth.models import User
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Branch, Client, ServiceType, Visit
from .views import ENTITIES


class RolesTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("load_demo", stdout=open("/dev/null", "w"))

    def login(self, username, password):
        self.assertTrue(self.client.login(username=username, password=password))

    def test_anonymous_redirected_to_login(self):
        response = self.client.get(reverse("visits:entity_list", args=["visits"]))
        self.assertRedirects(response, "/accounts/login/?next=/manage/visits/")

    def test_manager_can_open_every_page(self):
        self.login("manager", "Manager123!")
        for slug, entity in ENTITIES.items():
            obj = entity.model.objects.first()
            for url in [reverse("visits:entity_list", args=[slug]),
                        reverse("visits:entity_create", args=[slug]),
                        reverse("visits:entity_update", args=[slug, obj.pk]),
                        reverse("visits:entity_delete", args=[slug, obj.pk])]:
                self.assertEqual(self.client.get(url).status_code, 200, url)

    def test_manager_crud_branch(self):
        self.login("manager", "Manager123!")
        self.client.post(reverse("visits:entity_create", args=["branches"]),
                         {"name": "Южное", "address": "ул. Южная, 5", "phone": ""})
        branch = Branch.objects.get(name="Южное")
        self.client.post(reverse("visits:entity_update", args=["branches", branch.pk]),
                         {"name": "Южное-2", "address": "ул. Южная, 5", "phone": ""})
        branch.refresh_from_db()
        self.assertEqual(branch.name, "Южное-2")
        self.client.post(reverse("visits:entity_delete", args=["branches", branch.pk]))
        self.assertFalse(Branch.objects.filter(pk=branch.pk).exists())

    def test_protected_delete_shows_message(self):
        self.login("manager", "Manager123!")
        branch = Branch.objects.get(name="Центральное")
        response = self.client.post(reverse("visits:entity_delete", args=["branches", branch.pk]),
                                    follow=True)
        self.assertContains(response, "нельзя удалить")
        self.assertTrue(Branch.objects.filter(pk=branch.pk).exists())

    def test_operator_permissions(self):
        self.login("operator", "Operator123!")
        self.assertEqual(self.client.get(reverse("visits:entity_list", args=["branches"])).status_code, 200)
        self.assertEqual(self.client.get(reverse("visits:entity_create", args=["branches"])).status_code, 403)
        self.assertEqual(self.client.get(reverse("visits:entity_create", args=["visits"])).status_code, 200)
        self.assertEqual(self.client.get(reverse("visits:entity_create", args=["clients"])).status_code, 200)

    def test_client_permissions(self):
        self.login("client", "Client123!")
        self.assertEqual(self.client.get(reverse("visits:entity_list", args=["visits"])).status_code, 403)
        self.assertEqual(self.client.get(reverse("visits:entity_list", args=["branches"])).status_code, 200)
        response = self.client.get(reverse("visits:my_visits"))
        own = Client.objects.get(user__username="client")
        self.assertTrue(all(v.client == own for v in response.context["object_list"]))
        # чужое посещение недоступно
        foreign = Visit.objects.exclude(client=own).first()
        self.assertEqual(self.client.get(reverse("visits:visit_detail", args=[foreign.pk])).status_code, 404)

    def test_client_books_and_cancels_visit(self):
        self.login("client", "Client123!")
        moment = (timezone.localtime() + timedelta(days=5)).strftime("%Y-%m-%dT%H:%M")
        data = {"branch": Branch.objects.first().pk,
                "service_type": ServiceType.objects.first().pk,
                "visit_datetime": moment, "comment": "Хочу открыть вклад"}
        self.client.post(reverse("visits:my_visit_create"), data)
        visit = Visit.objects.get(comment="Хочу открыть вклад")
        self.assertEqual(visit.client.user.username, "client")
        self.client.post(reverse("visits:my_visit_cancel", args=[visit.pk]))
        self.assertFalse(Visit.objects.filter(pk=visit.pk).exists())

    def test_client_cannot_book_in_past(self):
        self.login("client", "Client123!")
        data = {"branch": Branch.objects.first().pk,
                "service_type": ServiceType.objects.first().pk,
                "visit_datetime": "2020-01-01T10:00", "comment": ""}
        response = self.client.post(reverse("visits:my_visit_create"), data)
        self.assertContains(response, "только на будущее время")

    def test_signup_creates_client_role(self):
        response = self.client.post(reverse("visits:signup"), {
            "username": "newuser", "password1": "Sup3r-Secret-9", "password2": "Sup3r-Secret-9",
            "full_name": "Новый  Клиент", "phone": "+7 900 123-45-67", "email": "n@example.com"})
        self.assertRedirects(response, reverse("visits:my_visits"))
        user = User.objects.get(username="newuser")
        self.assertTrue(user.groups.filter(name="Клиент").exists())
        self.assertEqual(user.client_profile.full_name, "Новый Клиент")
