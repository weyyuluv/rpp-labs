"""
Роли пользователей (группы Django) и их права доступа.

    Управляющий  - руководитель отделения: полный доступ ко всем сущностям.
    Операционист - сотрудник фронт-офиса: просматривает всё, ведёт клиентов,
                   паспорта и посещения; справочники и персонал - только просмотр.
    Клиент       - зарегистрированный клиент банка: видит отделения и типы
                   обращений, записывается на приём и видит только свои посещения.

Группы создаются автоматически после миграций (сигнал post_migrate, см. apps.py).
"""

from django.contrib.auth.models import Group, Permission

MANAGER = "Управляющий"
OPERATOR = "Операционист"
CLIENT = "Клиент"

ALL_MODELS = ["branch", "servicetype", "client", "passport", "employee", "visit"]


def perms(actions, models):
    """Список кодов прав вида 'add_visit' для указанных действий и моделей."""
    return [f"{action}_{model}" for action in actions for model in models]


ROLE_PERMISSIONS = {
    MANAGER: perms(["view", "add", "change", "delete"], ALL_MODELS),
    OPERATOR: perms(["view"], ALL_MODELS)
              + perms(["add", "change", "delete"], ["client", "passport", "visit"]),
    CLIENT: perms(["view"], ["branch", "servicetype"]),
}


def setup_roles(**kwargs):
    """Создаёт группы и назначает им права (идемпотентно)."""
    for role, codenames in ROLE_PERMISSIONS.items():
        group, _ = Group.objects.get_or_create(name=role)
        permissions = Permission.objects.filter(content_type__app_label="visits",
                                                codename__in=codenames)
        group.permissions.set(permissions)


def user_role(user):
    """Название роли пользователя для отображения в интерфейсе."""
    if not user.is_authenticated:
        return ""
    if user.is_superuser:
        return "Администратор"
    names = set(user.groups.values_list("name", flat=True))
    for role in (MANAGER, OPERATOR, CLIENT):
        if role in names:
            return role
    return "Без роли"
