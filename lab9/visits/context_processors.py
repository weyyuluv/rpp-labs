"""Контекст-процессор: роль текущего пользователя доступна во всех шаблонах."""

from .roles import user_role


def role(request):
    return {"user_role": user_role(request.user)}
