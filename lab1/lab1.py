"""
Лабораторная работа №1. Вариант 7.

Задание: из списка A удалить те цепочки нечётных элементов,
в которых нет ни одного элемента из списка B.

Пример:
    A[10]: 3 2 7 5 2 1 2 6 3 9
    B[5]:  1 2 5 4 8
    Результат A[7]: 2 7 5 2 1 2 6

Цепочка нечётных элементов - это максимальная подряд идущая
последовательность нечётных чисел. В примере цепочки: [3], [7 5], [1], [3 9].
Цепочки [3] и [3 9] не содержат ни одного элемента из B, поэтому удаляются.
"""

import random

# Границы для автоматической генерации списков
GEN_MIN_VALUE = 0
GEN_MAX_VALUE = 9


# ---------------------------------------------------------------------------
# Ввод данных
# ---------------------------------------------------------------------------

def read_int(prompt, min_value=None, max_value=None):
    """Считывает с клавиатуры целое число, повторяя запрос при ошибке ввода."""
    while True:
        raw = input(prompt).strip()
        try:
            value = int(raw)
        except ValueError:
            print(f"Ошибка: '{raw}' не является целым числом. Повторите ввод.")
            continue
        if min_value is not None and value < min_value:
            print(f"Ошибка: число должно быть не меньше {min_value}.")
            continue
        if max_value is not None and value > max_value:
            print(f"Ошибка: число должно быть не больше {max_value}.")
            continue
        return value


def parse_int_list(text):
    """
    Преобразует строку вида '3 2 7 5' в список целых чисел.
    Возвращает None, если хотя бы один элемент не является целым числом.
    """
    result = []
    for token in text.replace(",", " ").split():
        try:
            result.append(int(token))
        except ValueError:
            return None
    return result


def read_list_from_keyboard(name):
    """Считывает список целых чисел с клавиатуры (через пробел)."""
    while True:
        text = input(f"Введите элементы списка {name} через пробел: ")
        values = parse_int_list(text)
        if values is None:
            print("Ошибка: все элементы должны быть целыми числами. Повторите ввод.")
        elif not values:
            print("Ошибка: список не должен быть пустым. Повторите ввод.")
        else:
            return values


def generate_list(size, min_value=GEN_MIN_VALUE, max_value=GEN_MAX_VALUE):
    """Генерирует список заданного размера из случайных целых чисел."""
    return [random.randint(min_value, max_value) for _ in range(size)]


def input_list(name):
    """Запрашивает способ ввода списка и возвращает полученный список."""
    print(f"\nСпособ ввода списка {name}:")
    print("  1 - ввод с клавиатуры")
    print("  2 - автоматическая генерация")
    mode = read_int("Ваш выбор: ", 1, 2)
    if mode == 1:
        return read_list_from_keyboard(name)
    size = read_int(f"Введите размер списка {name} (1..100): ", 1, 100)
    values = generate_list(size)
    print(f"Сгенерирован список {name}: {format_list(name, values)}")
    return values


# ---------------------------------------------------------------------------
# Вспомогательные функции
# ---------------------------------------------------------------------------

def format_list(name, values):
    """Возвращает строку вида 'A[3]: 1 2 3'."""
    return f"{name}[{len(values)}]: " + " ".join(str(v) for v in values)


def is_odd(value):
    """Проверяет, является ли число нечётным."""
    return value % 2 != 0


# ---------------------------------------------------------------------------
# Реализация 1: без использования стандартных функций
# ---------------------------------------------------------------------------

def contains_manual(values, item):
    """Ручная проверка вхождения элемента в список (аналог оператора in)."""
    i = 0
    while i < length_manual(values):
        if values[i] == item:
            return True
        i += 1
    return False


def length_manual(values):
    """Ручной подсчёт длины списка (аналог len)."""
    count = 0
    for _ in values:
        count += 1
    return count


def remove_odd_chains_manual(a, b):
    """
    Удаляет из списка A цепочки нечётных элементов без элементов из B.
    Не использует стандартные функции (len, in, any, срезы, append и т.п.):
    результат собирается в новый список ручным копированием.
    """
    n = length_manual(a)
    result = []
    i = 0
    while i < n:
        if not is_odd(a[i]):
            # Чётный элемент всегда остаётся
            result += [a[i]]
            i += 1
            continue

        # Нашли начало цепочки нечётных элементов, ищем её конец
        start = i
        has_b_element = False
        while i < n and is_odd(a[i]):
            if contains_manual(b, a[i]):
                has_b_element = True
            i += 1

        # Если в цепочке есть элемент из B - копируем её в результат
        if has_b_element:
            j = start
            while j < i:
                result += [a[j]]
                j += 1
    return result


# ---------------------------------------------------------------------------
# Реализация 2: с использованием стандартных функций
# ---------------------------------------------------------------------------

def split_into_chains(values):
    """
    Генератор, разбивающий список на группы (признак_нечётности, элементы)
    с помощью itertools.groupby.
    """
    from itertools import groupby
    for odd, group in groupby(values, key=is_odd):
        yield odd, list(group)


def remove_odd_chains_builtin(a, b):
    """
    Удаляет из списка A цепочки нечётных элементов без элементов из B,
    используя стандартные средства Python: groupby, set, any, extend.
    """
    b_set = set(b)
    result = []
    for odd, chain in split_into_chains(a):
        if not odd or any(x in b_set for x in chain):
            result.extend(chain)
    return result


# ---------------------------------------------------------------------------
# Главная функция
# ---------------------------------------------------------------------------

def main():
    """Точка входа: ввод данных, обработка двумя способами и вывод."""
    print("Лабораторная работа №1, вариант 7")
    print("Удаление из A цепочек нечётных элементов, не содержащих элементов из B")
    try:
        a = input_list("A")
        b = input_list("B")
    except (KeyboardInterrupt, EOFError):
        print("\nВвод прерван пользователем.")
        return

    print("\nИсходные данные:")
    print(format_list("A", a))
    print(format_list("B", b))

    manual = remove_odd_chains_manual(a, b)
    builtin = remove_odd_chains_builtin(a, b)

    print("\nРезультат (без стандартных функций): " + format_list("A", manual))
    print("Результат (со стандартными функциями): " + format_list("A", builtin))
    if manual == builtin:
        print("Результаты обоих методов совпадают.")
    else:
        print("ВНИМАНИЕ: результаты методов различаются!")


if __name__ == "__main__":
    main()
