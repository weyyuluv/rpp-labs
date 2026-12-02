"""
Лабораторная работа №4. Классы. Вариант 7: история посещений банка.
Консольный интерфейс к классам из models.py (переработка ЛР №3).
"""

from models import BankVisit, Client, VisitJournal

DATA_FILE = "data.csv"

MENU = """
Меню:
  1 - количество файлов в директории
  2 - вывод, отсортированный по ФИО (строковое поле)
  3 - вывод, отсортированный по № (числовое поле)
  4 - посещения после заданной даты
  5 - посещения заданного типа
  6 - список клиентов
  7 - показать запись по индексу
  8 - добавить посещение
  9 - сохранить данные в файл
  10 - статистика по типам обращений
  0 - выход"""


def print_table(visits, title):
    """Печатает последовательность посещений в виде таблицы."""
    print(f"\n{title}")
    print(f"{'№':>3} | {'ФИО':<30} | {'Дата и время':<16} | Тип обращения")
    print("-" * 80)
    count = 0
    for visit in visits:          # работает и со списками, и с генераторами
        print(visit)              # используется перегруженный __str__
        count += 1
    if count == 0:
        print("(нет записей)")


def ask(prompt):
    """Ввод непустой строки."""
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("Ошибка: значение не может быть пустым.")


def ask_datetime(prompt):
    """Ввод даты и времени с проверкой через статический метод класса."""
    while True:
        try:
            return BankVisit.parse_datetime(ask(prompt + " (ДД.ММ.ГГГГ ЧЧ:ММ): "))
        except ValueError as error:
            print(f"Ошибка: {error}")


def add_visit(journal):
    """Создание нового посещения. Ошибки проверки из __setattr__ перехватываются."""
    while True:
        try:
            visit = BankVisit(journal.next_id(), ask("ФИО клиента: "),
                              ask("Дата и время (ДД.ММ.ГГГГ ЧЧ:ММ): "),
                              ask("Тип обращения: "))
            journal.add(visit)
            print(f"Добавлено: {visit!r}")
            return
        except ValueError as error:
            print(f"Ошибка: {error}. Повторите ввод.")


def main():
    """Главный цикл программы."""
    print("Лабораторная работа №4, вариант 7: история посещений банка (классы)")
    try:
        journal = VisitJournal.load(DATA_FILE)
    except FileNotFoundError:
        print(f"Файл {DATA_FILE} не найден, журнал пуст.")
        journal = VisitJournal()
    print(f"Загружен {journal!r}")

    while True:
        print(MENU)
        try:
            choice = input("Выберите пункт: ").strip()
            if choice == "1":
                path = input("Путь к директории [.]: ").strip() or "."
                try:
                    print(f"Файлов в '{path}': {VisitJournal.count_files(path)}")
                except OSError as error:
                    print(f"Ошибка: {error}")
            elif choice == "2":
                print_table(journal.sorted_by_fio(), "Сортировка по ФИО:")
            elif choice == "3":
                print_table(journal.sorted_by_id(), "Сортировка по №:")
            elif choice == "4":
                moment = ask_datetime("Показать посещения после")
                print_table(journal.visits_after(moment),
                            f"Посещения после {moment:%d.%m.%Y %H:%M}:")
            elif choice == "5":
                print("Типы обращений: " + ", ".join(journal.types()))
                visit_type = ask("Тип обращения: ")
                print_table(journal.by_type(visit_type), f"Тип '{visit_type}':")
            elif choice == "6":
                print("\nКлиенты (в порядке первого посещения):")
                for number, fio in enumerate(journal.fio_generator(), 1):
                    client = Client(number, fio)
                    print(f"  {client.id}. {client.short_name:<20} {client!r}")
            elif choice == "7":
                raw = input(f"Индекс (0..{len(journal) - 1}, допустимы отрицательные): ")
                try:
                    print(repr(journal[int(raw)]))
                except (ValueError, IndexError):
                    print("Ошибка: некорректный индекс.")
            elif choice == "8":
                add_visit(journal)
            elif choice == "9":
                journal.save(DATA_FILE)
                print(f"Сохранено в {DATA_FILE}")
            elif choice == "10":
                print("\nСтатистика по типам обращений:")
                for visit_type, count in journal.count_by_type().items():
                    print(f"  {visit_type:<20} {count}")
            elif choice == "0":
                break
            else:
                print("Неизвестный пункт меню.")
        except (KeyboardInterrupt, EOFError):
            print("\nВыход.")
            break


if __name__ == "__main__":
    main()
