"""
Лабораторная работа №4. Классы. Вариант 7.
Классы предметной области «История посещений банка».

Реализованные особенности (по заданию):
1. Итератор           - класс VisitIterator, метод VisitJournal.__iter__
2. Перегрузка операций - __repr__, __str__, __eq__, __lt__, __len__,
                         __contains__, __add__
3. Наследование        - Entity -> Person -> Client; Entity -> BankVisit
4. Запись в свойства   - только через __setattr__ (с проверкой значений)
5. Доступ по индексу   - VisitJournal.__getitem__ (индекс и срез)
6. Статические методы  - BankVisit.parse_datetime, VisitJournal.count_files и др.
7. Генераторы          - VisitJournal.visits_after, by_type, fio_generator
"""

import csv
import os
from datetime import datetime
from functools import total_ordering

DATETIME_FORMAT = "%Y-%m-%d %H:%M"
DELIMITER = ";"
FIELDS = ["id", "fio", "visit_datetime", "visit_type"]


class Entity:
    """
    Базовый класс сущности с целочисленным идентификатором.
    Все присваивания атрибутов проходят через __setattr__,
    где выполняется проверка значений (метод _validate).
    """

    def __init__(self, entity_id):
        self.id = entity_id

    def __setattr__(self, name, value):
        """Единая точка записи значений в свойства объекта."""
        value = self._validate(name, value)
        super().__setattr__(name, value)

    def _validate(self, name, value):
        """Проверяет и приводит значение атрибута. Переопределяется в потомках."""
        if name == "id":
            try:
                value = int(value)
            except (TypeError, ValueError):
                raise ValueError(f"Номер должен быть целым числом: {value!r}") from None
            if value <= 0:
                raise ValueError("Номер должен быть положительным")
        return value

    def __eq__(self, other):
        return type(self) is type(other) and self.id == other.id

    def __hash__(self):
        return hash((type(self).__name__, self.id))


class Person(Entity):
    """Человек: идентификатор и ФИО."""

    def __init__(self, entity_id, fio):
        super().__init__(entity_id)
        self.fio = fio

    def _validate(self, name, value):
        if name == "fio":
            value = " ".join(str(value).split())
            if not value:
                raise ValueError("ФИО не может быть пустым")
            return value
        return super()._validate(name, value)

    @property
    def short_name(self):
        """Фамилия и инициалы: 'Иванов И. И.'."""
        parts = self.fio.split()
        return " ".join([parts[0]] + [p[0] + "." for p in parts[1:]])

    def __repr__(self):
        return f"{type(self).__name__}(id={self.id}, fio={self.fio!r})"


class Client(Person):
    """Клиент банка (наследник Person) с номером телефона."""

    def __init__(self, entity_id, fio, phone=""):
        super().__init__(entity_id, fio)
        self.phone = phone

    def _validate(self, name, value):
        if name == "phone":
            digits = "".join(ch for ch in str(value) if ch.isdigit())
            if value and len(digits) < 10:
                raise ValueError(f"Некорректный телефон: {value!r}")
            return str(value)
        return super()._validate(name, value)


@total_ordering
class BankVisit(Entity):
    """Посещение банка: №, ФИО, дата и время, тип обращения."""

    def __init__(self, entity_id, fio, visit_datetime, visit_type):
        super().__init__(entity_id)
        self.fio = fio
        self.visit_datetime = visit_datetime
        self.visit_type = visit_type

    def _validate(self, name, value):
        if name == "fio":
            value = " ".join(str(value).split())
            if not value:
                raise ValueError("ФИО не может быть пустым")
        elif name == "visit_datetime":
            if isinstance(value, str):
                value = BankVisit.parse_datetime(value)
            if not isinstance(value, datetime):
                raise ValueError("Дата и время должны быть datetime или строкой")
        elif name == "visit_type":
            value = str(value).strip()
            if not value:
                raise ValueError("Тип обращения не может быть пустым")
        return super()._validate(name, value)

    # --- статические методы -------------------------------------------------

    @staticmethod
    def parse_datetime(text):
        """Разбирает дату из формата CSV или из формата ДД.ММ.ГГГГ ЧЧ:ММ."""
        for fmt in (DATETIME_FORMAT, "%d.%m.%Y %H:%M"):
            try:
                return datetime.strptime(text.strip(), fmt)
            except ValueError:
                continue
        raise ValueError(f"Неверный формат даты и времени: {text!r}")

    @staticmethod
    def from_row(row):
        """Создаёт объект из словаря-строки CSV."""
        return BankVisit(row["id"], row["fio"], row["visit_datetime"], row["visit_type"])

    def to_row(self):
        """Возвращает словарь для записи в CSV."""
        return {"id": self.id, "fio": self.fio,
                "visit_datetime": self.visit_datetime.strftime(DATETIME_FORMAT),
                "visit_type": self.visit_type}

    # --- перегрузка операций ------------------------------------------------

    def __repr__(self):
        return (f"BankVisit(id={self.id}, fio={self.fio!r}, "
                f"visit_datetime='{self.visit_datetime:%Y-%m-%d %H:%M}', "
                f"visit_type={self.visit_type!r})")

    def __str__(self):
        return (f"{self.id:>3} | {self.fio:<30} | "
                f"{self.visit_datetime:%d.%m.%Y %H:%M} | {self.visit_type}")

    def __lt__(self, other):
        """Посещения сравниваются по дате и времени."""
        if not isinstance(other, BankVisit):
            return NotImplemented
        return (self.visit_datetime, self.id) < (other.visit_datetime, other.id)

    def __eq__(self, other):
        return Entity.__eq__(self, other)

    __hash__ = Entity.__hash__


class VisitIterator:
    """Итератор по журналу посещений (реализует протокол итератора)."""

    def __init__(self, items):
        self._items = items
        self._index = 0

    def __iter__(self):
        return self

    def __next__(self):
        if self._index >= len(self._items):
            raise StopIteration
        item = self._items[self._index]
        self._index += 1
        return item


class VisitJournal:
    """Журнал (коллекция) посещений банка."""

    def __init__(self, visits=None):
        self._visits = list(visits or [])

    # --- работа с файлами ---------------------------------------------------

    @staticmethod
    def count_files(directory):
        """Количество файлов в директории."""
        return sum(1 for name in os.listdir(directory)
                   if os.path.isfile(os.path.join(directory, name)))

    @classmethod
    def load(cls, path):
        """Загружает журнал из CSV-файла; некорректные строки пропускаются."""
        journal = cls()
        with open(path, encoding="utf-8", newline="") as f:
            for line_no, row in enumerate(csv.DictReader(f, delimiter=DELIMITER), 2):
                try:
                    journal.add(BankVisit.from_row(row))
                except (ValueError, KeyError) as error:
                    print(f"Строка {line_no} пропущена: {error}")
        return journal

    def save(self, path):
        """Сохраняет журнал в CSV-файл."""
        with open(path, "w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDS, delimiter=DELIMITER)
            writer.writeheader()
            for visit in self.sorted_by_id():
                writer.writerow(visit.to_row())

    # --- изменение ----------------------------------------------------------

    def next_id(self):
        """Следующий свободный номер."""
        return max((v.id for v in self._visits), default=0) + 1

    def add(self, visit):
        """Добавляет посещение; номер должен быть уникальным."""
        if visit in self:
            raise ValueError(f"Посещение №{visit.id} уже есть в журнале")
        self._visits.append(visit)
        return visit

    # --- перегрузка операций ------------------------------------------------

    def __iter__(self):
        return VisitIterator(self._visits)

    def __getitem__(self, index):
        """Доступ по индексу и по срезу (срез возвращает новый журнал)."""
        if isinstance(index, slice):
            return VisitJournal(self._visits[index])
        return self._visits[index]

    def __len__(self):
        return len(self._visits)

    def __contains__(self, visit):
        return any(v.id == visit.id for v in self._visits)

    def __add__(self, other):
        """Объединение двух журналов (повторяющиеся номера не дублируются)."""
        result = VisitJournal(self._visits)
        for visit in other:
            if visit not in result:
                result.add(visit)
        return result

    def __repr__(self):
        return f"VisitJournal(посещений: {len(self)})"

    # --- сортировки ---------------------------------------------------------

    def sorted_by_fio(self):
        """Сортировка по строковому полю ФИО."""
        return sorted(self._visits, key=lambda v: (v.fio, v.id))

    def sorted_by_id(self):
        """Сортировка по числовому полю №."""
        return sorted(self._visits, key=lambda v: v.id)

    def sorted_by_date(self):
        """Сортировка по дате (использует перегруженный оператор <)."""
        return sorted(self._visits)

    # --- генераторы ---------------------------------------------------------

    def visits_after(self, moment):
        """Генератор посещений после заданного момента времени."""
        for visit in self.sorted_by_id():
            if visit.visit_datetime > moment:
                yield visit

    def by_type(self, visit_type):
        """Генератор посещений заданного типа (без учёта регистра)."""
        visit_type = visit_type.lower()
        return (v for v in self.sorted_by_id() if v.visit_type.lower() == visit_type)

    def fio_generator(self):
        """Генератор уникальных ФИО клиентов в порядке первого посещения."""
        seen = set()
        for visit in self.sorted_by_date():
            if visit.fio not in seen:
                seen.add(visit.fio)
                yield visit.fio

    def types(self):
        """Множество всех типов обращений."""
        return sorted({v.visit_type for v in self._visits})

    def count_by_type(self):
        """Статистика: количество посещений по каждому типу обращения."""
        stats = {}
        for visit in self:
            stats[visit.visit_type] = stats.get(visit.visit_type, 0) + 1
        return dict(sorted(stats.items(), key=lambda item: -item[1]))
