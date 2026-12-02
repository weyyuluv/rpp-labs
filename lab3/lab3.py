"""
Лабораторная работа №3. Файлы и словари. Вариант 7.

Предметная область: история посещений банка
(№, ФИО, дата и время, тип обращения).

Функции программы:
1. Подсчёт количества файлов в заданной директории.
2. Чтение данных из data.csv в словарь {№: запись}, где запись - словарь полей.
   2.1. Вывод записей, отсортированных по строковому полю (ФИО).
   2.2. Вывод записей, отсортированных по числовому полю (№).
   2.3. Вывод записей по критерию (посещения после заданной даты
        или посещения заданного типа).
3. Добавление новой записи и сохранение данных обратно в файл.
"""

import csv
import os
from datetime import datetime

DATA_FILE = "data.csv"
DELIMITER = ";"
DATETIME_FORMAT = "%Y-%m-%d %H:%M"
FIELDS = ["id", "fio", "visit_datetime", "visit_type"]
HEADERS = {"id": "№", "fio": "ФИО", "visit_datetime": "Дата и время",
           "visit_type": "Тип обращения"}


# ---------------------------------------------------------------------------
# Работа с директорией
# ---------------------------------------------------------------------------

def count_files(directory):
    """Возвращает количество файлов (не папок) в указанной директории."""
    return sum(1 for name in os.listdir(directory)
               if os.path.isfile(os.path.join(directory, name)))


# ---------------------------------------------------------------------------
# Чтение и запись CSV
# ---------------------------------------------------------------------------

def load_visits(path):
    """
    Читает CSV-файл и возвращает словарь {№: {поле: значение}}.
    Номер преобразуется в int, дата - в datetime.
    """
    visits = {}
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f, delimiter=DELIMITER)
        for line_no, row in enumerate(reader, start=2):
            try:
                visit_id = int(row["id"])
                visits[visit_id] = {
                    "id": visit_id,
                    "fio": row["fio"].strip(),
                    "visit_datetime": datetime.strptime(
                        row["visit_datetime"].strip(), DATETIME_FORMAT),
                    "visit_type": row["visit_type"].strip(),
                }
            except (ValueError, KeyError, AttributeError) as error:
                print(f"Строка {line_no} пропущена (ошибка формата: {error})")
    return visits


def save_visits(path, visits):
    """Сохраняет словарь посещений в CSV-файл."""
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS, delimiter=DELIMITER)
        writer.writeheader()
        for visit in sorted(visits.values(), key=lambda v: v["id"]):
            row = dict(visit)
            row["visit_datetime"] = visit["visit_datetime"].strftime(DATETIME_FORMAT)
            writer.writerow(row)


# ---------------------------------------------------------------------------
# Вывод
# ---------------------------------------------------------------------------

def format_visit(visit):
    """Форматирует одну запись в строку таблицы."""
    return (f"{visit['id']:>3} | {visit['fio']:<30} | "
            f"{visit['visit_datetime']:%d.%m.%Y %H:%M} | {visit['visit_type']}")


def print_visits(visits, title):
    """Печатает список записей в виде таблицы."""
    print(f"\n{title}")
    print(f"{'№':>3} | {'ФИО':<30} | {'Дата и время':<16} | Тип обращения")
    print("-" * 80)
    if not visits:
        print("(нет записей)")
    for visit in visits:
        print(format_visit(visit))


# ---------------------------------------------------------------------------
# Сортировка и фильтрация
# ---------------------------------------------------------------------------

def sort_by_fio(visits):
    """Сортировка по строковому полю ФИО (по алфавиту)."""
    return sorted(visits.values(), key=lambda v: v["fio"])


def sort_by_id(visits, reverse=False):
    """Сортировка по числовому полю №."""
    return sorted(visits.values(), key=lambda v: v["id"], reverse=reverse)


def filter_after(visits, moment):
    """Посещения, совершённые после указанного момента времени."""
    return [v for v in sort_by_id(visits) if v["visit_datetime"] > moment]


def filter_by_type(visits, visit_type):
    """Посещения с заданным типом обращения (без учёта регистра)."""
    visit_type = visit_type.lower()
    return [v for v in sort_by_id(visits) if v["visit_type"].lower() == visit_type]


# ---------------------------------------------------------------------------
# Ввод с клавиатуры
# ---------------------------------------------------------------------------

def read_nonempty(prompt):
    """Считывает непустую строку."""
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("Ошибка: значение не может быть пустым.")


def read_datetime(prompt):
    """Считывает дату и время в формате ДД.ММ.ГГГГ ЧЧ:ММ."""
    while True:
        raw = input(prompt + " (ДД.ММ.ГГГГ ЧЧ:ММ): ").strip()
        try:
            return datetime.strptime(raw, "%d.%m.%Y %H:%M")
        except ValueError:
            print("Ошибка: неверный формат даты и времени.")


def add_visit(visits):
    """Запрашивает данные нового посещения и добавляет его в словарь."""
    new_id = max(visits, default=0) + 1
    visit = {
        "id": new_id,
        "fio": read_nonempty("ФИО клиента: "),
        "visit_datetime": read_datetime("Дата и время посещения"),
        "visit_type": read_nonempty("Тип обращения: "),
    }
    visits[new_id] = visit
    print(f"Добавлена запись №{new_id}")
    return visit


# ---------------------------------------------------------------------------
# Меню
# ---------------------------------------------------------------------------

MENU = """
Меню:
  1 - количество файлов в директории
  2 - вывод, отсортированный по ФИО (строковое поле)
  3 - вывод, отсортированный по № (числовое поле)
  4 - посещения после заданной даты
  5 - посещения заданного типа
  6 - добавить посещение
  7 - сохранить данные в файл
  0 - выход"""


def main():
    """Главный цикл программы."""
    print("Лабораторная работа №3, вариант 7: история посещений банка")
    try:
        visits = load_visits(DATA_FILE)
    except FileNotFoundError:
        print(f"Файл {DATA_FILE} не найден, начинаем с пустого списка.")
        visits = {}
    print(f"Загружено записей: {len(visits)}")

    while True:
        print(MENU)
        try:
            choice = input("Выберите пункт: ").strip()
            if choice == "1":
                directory = input("Путь к директории [.]: ").strip() or "."
                try:
                    print(f"Количество файлов в '{directory}': {count_files(directory)}")
                except OSError as error:
                    print(f"Ошибка доступа к директории: {error}")
            elif choice == "2":
                print_visits(sort_by_fio(visits), "Сортировка по ФИО:")
            elif choice == "3":
                print_visits(sort_by_id(visits), "Сортировка по №:")
            elif choice == "4":
                moment = read_datetime("Показать посещения после")
                print_visits(filter_after(visits, moment),
                             f"Посещения после {moment:%d.%m.%Y %H:%M}:")
            elif choice == "5":
                types = sorted({v["visit_type"] for v in visits.values()})
                print("Имеющиеся типы: " + ", ".join(types))
                visit_type = read_nonempty("Тип обращения: ")
                print_visits(filter_by_type(visits, visit_type),
                             f"Посещения с типом '{visit_type}':")
            elif choice == "6":
                add_visit(visits)
            elif choice == "7":
                save_visits(DATA_FILE, visits)
                print(f"Данные сохранены в {DATA_FILE}")
            elif choice == "0":
                break
            else:
                print("Неизвестный пункт меню.")
        except (KeyboardInterrupt, EOFError):
            print("\nВыход.")
            break


if __name__ == "__main__":
    main()
