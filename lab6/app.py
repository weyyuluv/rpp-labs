"""
Лабораторная работа №6. Основы web-разработки (CherryPy + peewee).
Вариант 7: история посещений банка.

Web-интерфейс:
    /                 - главная страница
    /visits           - список посещений (+ фильтр по типу обращения)
    /visits/add       - добавление посещения (таблица с внешними ключами)
    /visits/edit?id=  - изменение посещения
    /visits/delete    - удаление посещения (POST)
    /clients, /branches, /types - справочники (просмотр и добавление)

Запуск: python app.py, затем открыть http://127.0.0.1:8080
"""

import html
from datetime import datetime

import cherrypy
from peewee import DoesNotExist, IntegrityError

from db import Branch, Client, ServiceType, Visit, database, init_db

DT_INPUT_FORMAT = "%Y-%m-%dT%H:%M"   # формат поля <input type="datetime-local">

STYLE = """
body{font-family:Arial,sans-serif;margin:0;background:#f4f6f8;color:#222}
header{background:#1f4e79;color:#fff;padding:12px 24px}
header a{color:#fff;margin-right:18px;text-decoration:none;font-weight:bold}
main{padding:20px 24px;max-width:1100px}
table{border-collapse:collapse;width:100%;background:#fff}
th,td{border:1px solid #d0d7de;padding:6px 10px;text-align:left}
th{background:#e8eef4}
form.inline{display:inline}
label{display:block;margin-top:10px}
input,select,textarea{padding:5px;min-width:320px}
button,.btn{background:#1f4e79;color:#fff;border:0;padding:6px 14px;cursor:pointer;
            text-decoration:none;border-radius:3px;display:inline-block;margin-top:10px}
.danger{background:#b42318}
.error{color:#b42318;font-weight:bold}
"""


def esc(value):
    """Экранирование HTML для безопасного вывода пользовательских данных."""
    return html.escape(str(value))


def page(title, body):
    """Оборачивает содержимое в общий шаблон страницы."""
    return f"""<!DOCTYPE html>
<html lang="ru"><head><meta charset="utf-8"><title>{esc(title)}</title>
<style>{STYLE}</style></head>
<body><header>
<a href="/">Главная</a><a href="/visits/">Посещения</a><a href="/clients">Клиенты</a>
<a href="/branches">Отделения</a><a href="/types">Типы обращений</a>
</header><main><h2>{esc(title)}</h2>{body}</main></body></html>"""


def options(query, selected_id=None):
    """Формирует <option> для выпадающего списка по записям таблицы."""
    return "".join(
        f'<option value="{obj.id}"{" selected" if obj.id == selected_id else ""}>'
        f'{esc(obj)}</option>' for obj in query)


def table(headers, rows):
    """Формирует HTML-таблицу. rows - список списков уже экранированных ячеек."""
    head = "".join(f"<th>{h}</th>" for h in headers)
    body = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    if not rows:
        body = f'<tr><td colspan="{len(headers)}">Нет данных</td></tr>'
    return f"<table><tr>{head}</tr>{body}</table>"


class VisitsPage:
    """Раздел «Посещения»: список, добавление, изменение, удаление."""

    @cherrypy.expose
    def index(self, service_type=""):
        query = (Visit.select(Visit, Client, Branch, ServiceType)
                 .join(Client).switch(Visit).join(Branch).switch(Visit).join(ServiceType)
                 .order_by(Visit.visit_datetime.desc()))
        if service_type.isdigit():
            query = query.where(Visit.service_type == int(service_type))
        rows = [[
            str(v.id), esc(v.client.fio), f"{v.visit_datetime:%d.%m.%Y %H:%M}",
            esc(v.service_type.name), esc(v.branch.name), esc(v.comment),
            f'<a href="/visits/edit?id={v.id}">Изменить</a> '
            f'<form class="inline" method="post" action="/visits/delete" '
            f'onsubmit="return confirm(\'Удалить посещение?\')">'
            f'<input type="hidden" name="id" value="{v.id}">'
            f'<button class="danger" style="margin:0">Удалить</button></form>'
        ] for v in query]
        selected = int(service_type) if service_type.isdigit() else None
        filter_form = (
            '<form method="get">Тип обращения: <select name="service_type" '
            'onchange="this.form.submit()"><option value="">— все —</option>'
            f'{options(ServiceType.select().order_by(ServiceType.name), selected)}'
            '</select></form><br>')
        body = (filter_form + '<a class="btn" href="/visits/add">+ Добавить посещение</a><br><br>'
                + table(["№", "ФИО клиента", "Дата и время", "Тип обращения",
                         "Отделение", "Комментарий", ""], rows))
        return page("Посещения банка", body)

    @staticmethod
    def _form(action, visit=None, error=""):
        """HTML-форма посещения (общая для добавления и изменения)."""
        dt = visit.visit_datetime if visit else datetime.now()
        return (
            (f'<p class="error">{esc(error)}</p>' if error else "")
            + f'<form method="post" action="{action}">'
            + (f'<input type="hidden" name="id" value="{visit.id}">' if visit else "")
            + '<label>Клиент<br><select name="client_id" required>'
            + options(Client.select().order_by(Client.fio), visit.client_id if visit else None)
            + '</select></label>'
            + '<label>Отделение<br><select name="branch_id" required>'
            + options(Branch.select(), visit.branch_id if visit else None) + '</select></label>'
            + '<label>Тип обращения<br><select name="service_type_id" required>'
            + options(ServiceType.select().order_by(ServiceType.name),
                      visit.service_type_id if visit else None) + '</select></label>'
            + f'<label>Дата и время<br><input type="datetime-local" name="visit_datetime" '
              f'value="{dt:{DT_INPUT_FORMAT}}" required></label>'
            + f'<label>Комментарий<br><textarea name="comment" rows="3">'
              f'{esc(visit.comment) if visit else ""}</textarea></label>'
            + '<button type="submit">Сохранить</button> '
              '<a class="btn" href="/visits/">Отмена</a></form>')

    @staticmethod
    def _parse(client_id, branch_id, service_type_id, visit_datetime, comment):
        """Проверяет данные формы и возвращает словарь полей модели Visit."""
        try:
            return {
                "client": Client.get_by_id(int(client_id)),
                "branch": Branch.get_by_id(int(branch_id)),
                "service_type": ServiceType.get_by_id(int(service_type_id)),
                "visit_datetime": datetime.strptime(visit_datetime, DT_INPUT_FORMAT),
                "comment": comment.strip(),
            }
        except (ValueError, TypeError):
            raise ValueError("Некорректные данные формы") from None
        except DoesNotExist:
            raise ValueError("Выбранная запись справочника не найдена") from None

    @cherrypy.expose
    def add(self, **form):
        if cherrypy.request.method == "POST":
            try:
                Visit.create(**self._parse(**self._fields(form)))
                raise cherrypy.HTTPRedirect("/visits/")
            except ValueError as error:
                return page("Новое посещение", self._form("/visits/add", error=str(error)))
        if not Client.select().exists():
            return page("Новое посещение",
                        '<p>Сначала добавьте клиента на странице <a href="/clients">Клиенты</a>.</p>')
        return page("Новое посещение", self._form("/visits/add"))

    @cherrypy.expose
    def edit(self, id=None, **form):
        visit = Visit.get_or_none(Visit.id == id) if str(id).isdigit() else None
        if visit is None:
            raise cherrypy.HTTPError(404, "Посещение не найдено")
        if cherrypy.request.method == "POST":
            try:
                for field, value in self._parse(**self._fields(form)).items():
                    setattr(visit, field, value)
                visit.save()
                raise cherrypy.HTTPRedirect("/visits/")
            except ValueError as error:
                return page(f"Посещение №{visit.id}",
                            self._form("/visits/edit", visit, str(error)))
        return page(f"Изменение посещения №{visit.id}", self._form("/visits/edit", visit))

    @cherrypy.expose
    def delete(self, id=None):
        if cherrypy.request.method != "POST":
            raise cherrypy.HTTPError(405)
        Visit.delete().where(Visit.id == id).execute()
        raise cherrypy.HTTPRedirect("/visits/")

    @staticmethod
    def _fields(form):
        """Извлекает из формы только ожидаемые поля."""
        keys = ["client_id", "branch_id", "service_type_id", "visit_datetime", "comment"]
        return {k: form.get(k, "") for k in keys}


class Root:
    """Корневой обработчик: главная страница и справочники."""

    visits = VisitsPage()

    @cherrypy.expose
    def index(self):
        stats = table(["Таблица", "Записей"], [
            ["Посещения", Visit.select().count()], ["Клиенты", Client.select().count()],
            ["Отделения", Branch.select().count()],
            ["Типы обращений", ServiceType.select().count()]])
        return page("История посещений банка",
                    "<p>Лабораторная работа №6, вариант 7. CherryPy + peewee + SQLite.</p>"
                    + stats)

    @cherrypy.expose
    def clients(self, fio="", phone=""):
        error = ""
        if cherrypy.request.method == "POST":
            if fio.strip():
                Client.create(fio=" ".join(fio.split()), phone=phone.strip())
                raise cherrypy.HTTPRedirect("/clients")
            error = "ФИО не может быть пустым"
        rows = [[str(c.id), esc(c.fio), esc(c.phone), str(c.visits.count())]
                for c in Client.select().order_by(Client.fio)]
        form = ('<h3>Новый клиент</h3><form method="post">'
                '<label>ФИО<br><input name="fio" required></label>'
                '<label>Телефон<br><input name="phone"></label>'
                '<button>Добавить</button></form>')
        return page("Клиенты", (f'<p class="error">{error}</p>' if error else "")
                    + table(["№", "ФИО", "Телефон", "Посещений"], rows) + form)

    @cherrypy.expose
    def branches(self, name="", address=""):
        error = ""
        if cherrypy.request.method == "POST":
            try:
                if not name.strip() or not address.strip():
                    raise ValueError("Заполните все поля")
                Branch.create(name=name.strip(), address=address.strip())
                raise cherrypy.HTTPRedirect("/branches")
            except IntegrityError:
                error = "Отделение с таким названием уже существует"
            except ValueError as e:
                error = str(e)
        rows = [[str(b.id), esc(b.name), esc(b.address), str(b.visits.count())]
                for b in Branch.select()]
        form = ('<h3>Новое отделение</h3><form method="post">'
                '<label>Название<br><input name="name" required></label>'
                '<label>Адрес<br><input name="address" required></label>'
                '<button>Добавить</button></form>')
        return page("Отделения", (f'<p class="error">{esc(error)}</p>' if error else "")
                    + table(["№", "Название", "Адрес", "Посещений"], rows) + form)

    @cherrypy.expose
    def types(self, name=""):
        error = ""
        if cherrypy.request.method == "POST":
            try:
                if not name.strip():
                    raise ValueError("Название не может быть пустым")
                ServiceType.create(name=name.strip())
                raise cherrypy.HTTPRedirect("/types")
            except IntegrityError:
                error = "Такой тип уже существует"
            except ValueError as e:
                error = str(e)
        rows = [[str(t.id), esc(t.name), str(t.visits.count())]
                for t in ServiceType.select().order_by(ServiceType.name)]
        form = ('<h3>Новый тип обращения</h3><form method="post">'
                '<label>Название<br><input name="name" required></label>'
                '<button>Добавить</button></form>')
        return page("Типы обращений", (f'<p class="error">{esc(error)}</p>' if error else "")
                    + table(["№", "Тип", "Посещений"], rows) + form)


def open_db():
    """Открывает соединение с БД перед каждым запросом."""
    database.connect(reuse_if_open=True)


def close_db():
    """Закрывает соединение после обработки запроса."""
    if not database.is_closed():
        database.close()


cherrypy.tools.db_open = cherrypy.Tool("on_start_resource", open_db)
cherrypy.tools.db_close = cherrypy.Tool("on_end_request", close_db)

if __name__ == "__main__":
    init_db()
    close_db()
    cherrypy.config.update({"server.socket_host": "127.0.0.1", "server.socket_port": 8080})
    cherrypy.quickstart(Root(), "/", {"/": {"tools.db_open.on": True,
                                            "tools.db_close.on": True,
                                            "tools.encode.encoding": "utf-8"}})
