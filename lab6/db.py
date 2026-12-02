"""
Лабораторная работа №6. Модели базы данных (ORM peewee).
Предметная область: история посещений банка (вариант 7).

Таблицы:
    Branch      - отделения банка
    ServiceType - типы обращений
    Client      - клиенты
    Visit       - посещения (внешние ключи на Client, Branch, ServiceType)
"""

import csv
import os
from datetime import datetime

from peewee import (CharField, DateTimeField, ForeignKeyField, Model,
                    SqliteDatabase, TextField)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "bank.sqlite3")
CSV_PATH = os.path.join(BASE_DIR, "data.csv")

database = SqliteDatabase(DB_PATH, pragmas={"foreign_keys": 1})


class BaseModel(Model):
    """Базовая модель: все таблицы хранятся в одной БД."""

    class Meta:
        database = database


class Branch(BaseModel):
    """Отделение банка."""
    name = CharField(unique=True, verbose_name="Название")
    address = CharField(verbose_name="Адрес")

    def __str__(self):
        return self.name


class ServiceType(BaseModel):
    """Тип обращения (открытие счёта, консультация и т.п.)."""
    name = CharField(unique=True, verbose_name="Тип обращения")

    def __str__(self):
        return self.name


class Client(BaseModel):
    """Клиент банка."""
    fio = CharField(verbose_name="ФИО")
    phone = CharField(default="", verbose_name="Телефон")

    def __str__(self):
        return self.fio


class Visit(BaseModel):
    """Посещение банка клиентом."""
    client = ForeignKeyField(Client, backref="visits", on_delete="CASCADE")
    branch = ForeignKeyField(Branch, backref="visits", on_delete="RESTRICT")
    service_type = ForeignKeyField(ServiceType, backref="visits", on_delete="RESTRICT")
    visit_datetime = DateTimeField(default=datetime.now)
    comment = TextField(default="")


MODELS = [Branch, ServiceType, Client, Visit]


def init_db(seed=True):
    """Создаёт таблицы и при пустой БД заполняет её начальными данными."""
    database.connect(reuse_if_open=True)
    database.create_tables(MODELS)
    if seed and Visit.select().count() == 0:
        seed_data()


def seed_data():
    """Заполнение БД: отделения + посещения из data.csv (ЛР №3)."""
    with database.atomic():
        central = Branch.create(name="Центральное", address="г. Ульяновск, ул. Гончарова, 1")
        north = Branch.create(name="Северное", address="г. Ульяновск, пр. Ульяновский, 12")
        branches = [central, north]
        if not os.path.exists(CSV_PATH):
            return
        with open(CSV_PATH, encoding="utf-8", newline="") as f:
            for i, row in enumerate(csv.DictReader(f, delimiter=";")):
                client, _ = Client.get_or_create(fio=row["fio"])
                service, _ = ServiceType.get_or_create(name=row["visit_type"])
                Visit.create(
                    client=client, branch=branches[i % 2], service_type=service,
                    visit_datetime=datetime.strptime(row["visit_datetime"], "%Y-%m-%d %H:%M"))
