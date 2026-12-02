from django.apps import AppConfig
from django.db.models.signals import post_migrate


class VisitsConfig(AppConfig):
    name = "visits"
    verbose_name = "Посещения банка"

    def ready(self):
        # После каждой миграции создаём/обновляем группы-роли и их права
        from .roles import setup_roles
        post_migrate.connect(setup_roles, sender=self)
