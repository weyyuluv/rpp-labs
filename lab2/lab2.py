"""
Лабораторная работа №2. Двумерные структуры данных. Вариант 7.

Задание: выполнить обработку элементов прямоугольной матрицы A,
имеющей N строк и M столбцов. Найти сумму элементов всей матрицы.
Определить, какую долю в этой сумме составляет сумма элементов каждой строки.
Результат оформить в виде матрицы из N строк и M+1 столбцов
(последний столбец - доля суммы строки в общей сумме).

Исходная матрица генерируется автоматически (numpy),
исходные данные и результат сохраняются в файл.
"""

import sys
from datetime import datetime

import numpy as np

# Параметры генерации по умолчанию
DEFAULT_ROWS = 5
DEFAULT_COLS = 4
GEN_MIN_VALUE = -10
GEN_MAX_VALUE = 20
RESULT_FILE = "result.txt"


def read_positive_int(prompt, default):
    """
    Считывает с клавиатуры положительное целое число.
    Пустой ввод - значение по умолчанию; при ошибке ввод повторяется.
    """
    while True:
        raw = input(f"{prompt} [{default}]: ").strip()
        if raw == "":
            return default
        try:
            value = int(raw)
        except ValueError:
            print("Ошибка: требуется целое число.")
            continue
        if value <= 0:
            print("Ошибка: число должно быть больше нуля.")
            continue
        return value


def generate_matrix(rows, cols, low=GEN_MIN_VALUE, high=GEN_MAX_VALUE, seed=None):
    """Генерирует матрицу rows x cols из случайных целых чисел [low, high]."""
    rng = np.random.default_rng(seed)
    return rng.integers(low, high + 1, size=(rows, cols))


def total_sum(matrix):
    """Возвращает сумму всех элементов матрицы."""
    return matrix.sum()


def row_sums(matrix):
    """Возвращает вектор сумм элементов каждой строки."""
    return matrix.sum(axis=1)


def row_shares(matrix):
    """
    Вычисляет долю суммы каждой строки в общей сумме матрицы.
    Если общая сумма равна нулю, доля не определена - возвращается NaN.
    """
    total = total_sum(matrix)
    sums = row_sums(matrix)
    if total == 0:
        return np.full(sums.shape, np.nan)
    return sums / total


def build_result(matrix):
    """
    Формирует результирующую матрицу N x (M+1):
    исходная матрица + столбец долей сумм строк.
    """
    shares = row_shares(matrix)
    return np.column_stack((matrix.astype(float), shares))


def format_matrix(matrix, precision=4):
    """Возвращает строковое представление матрицы с заданной точностью."""
    return np.array2string(matrix, precision=precision, suppress_small=True,
                           max_line_width=200)


def save_report(path, matrix, result):
    """Сохраняет исходные данные и результат обработки в текстовый файл."""
    n, m = matrix.shape
    with open(path, "w", encoding="utf-8") as f:
        f.write("Лабораторная работа №2, вариант 7\n")
        f.write(f"Дата и время расчёта: {datetime.now():%d.%m.%Y %H:%M:%S}\n\n")
        f.write(f"Исходная матрица A ({n} x {m}):\n")
        f.write(format_matrix(matrix) + "\n\n")
        f.write(f"Сумма всех элементов: {total_sum(matrix)}\n")
        f.write(f"Суммы строк: {row_sums(matrix).tolist()}\n\n")
        f.write(f"Результат ({n} x {m + 1}), последний столбец - доля суммы строки:\n")
        f.write(format_matrix(result) + "\n")
    # Дополнительно сохраняем результат в CSV для дальнейшей обработки
    np.savetxt(path.rsplit(".", 1)[0] + ".csv", result, delimiter=";",
               fmt="%.4f", encoding="utf-8")


def main():
    """Точка входа: генерация, обработка, вывод и сохранение результатов."""
    print("Лабораторная работа №2, вариант 7")
    try:
        n = read_positive_int("Количество строк N", DEFAULT_ROWS)
        m = read_positive_int("Количество столбцов M", DEFAULT_COLS)
    except (KeyboardInterrupt, EOFError):
        print("\nВвод прерван.")
        sys.exit(1)

    matrix = generate_matrix(n, m)
    result = build_result(matrix)

    print("\nИсходная матрица A:")
    print(format_matrix(matrix))
    print(f"\nСумма всех элементов: {total_sum(matrix)}")
    if total_sum(matrix) == 0:
        print("Сумма равна нулю - доли не определены (NaN).")
    print("\nРезультат (последний столбец - доля суммы строки):")
    print(format_matrix(result))
    print(f"Контроль: сумма долей = {np.nansum(row_shares(matrix)):.4f}")

    save_report(RESULT_FILE, matrix, result)
    print(f"\nИсходные данные и результат сохранены в файл {RESULT_FILE}")


if __name__ == "__main__":
    main()
