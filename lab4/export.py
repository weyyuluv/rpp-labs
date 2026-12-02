"""
Экспорт журнала посещений банка в текстовый отчёт (ветка feature/export).
Запуск: python export.py [имя_файла]
"""

import sys
from datetime import datetime

from models import VisitJournal

DATA_FILE = "data.csv"


def export_to_txt(journal, path):
    """Сохраняет журнал в виде таблицы в текстовый файл."""
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"Журнал посещений банка на {datetime.now():%d.%m.%Y %H:%M}\n")
        f.write(f"Всего посещений: {len(journal)}\n\n")
        for visit in journal.sorted_by_date():
            f.write(str(visit) + "\n")


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "report.txt"
    export_to_txt(VisitJournal.load(DATA_FILE), target)
    print(f"Отчёт сохранён в {target}")
