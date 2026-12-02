# ЛР5. Git

Все действия выполнялись в консоли над исходными кодами ЛР4 (`lab4/`).
Полный вывод команд пунктов 2.1–2.6 — в файле [`console_log_part1.txt`](console_log_part1.txt).

| Пункт | Команды | Что делают |
|-------|---------|------------|
| 2.1 Локальный репозиторий | `git init`<br>`git config user.name / user.email` | создаёт репозиторий, задаёт автора коммитов |
| 2.2 Добавление файлов | `git status`<br>`git add README.md lab4/models.py lab4/main.py lab4/data.csv` | показывает неотслеживаемые файлы, добавляет файлы в индекс |
| 2.3 Игнорируемый файл | `.gitignore` с `notes.txt`, `__pycache__/`<br>`git status --ignored` | файл личных заметок `notes.txt` не попадает в репозиторий (`!!` в выводе) |
| 2.4 Фиксация | `git commit -m "..."`<br>`git log --oneline` | первый коммит |
| 2.5 Изменения | `git status --short`, `git diff`<br>`git commit -am "..."` | изменены README.md и data.csv, просмотр разницы и фиксация |
| 2.6 Ветки и слияние | `git branch feature/statistics`<br>`git checkout -b feature/export`<br>`git checkout ...`, `git commit ...`<br>`git merge feature/statistics` (fast-forward)<br>`git merge --no-ff feature/export` | две ветки с разными доработками (статистика по типам обращений, экспорт в txt), слияние обеих в `main` |
| 2.7 GitHub | `git remote add origin https://github.com/weyyuluv/rpp-labs.git`<br>`git push -u origin main`<br>`git push origin feature/statistics feature/export` | отправка `main` и обеих веток в удалённый репозиторий |
| 2.8 Клонирование | `git clone https://github.com/weyyuluv/rpp-labs.git rpp-labs-clone` | копия репозитория в другой папке |
| 2.9 Конфликт | в клоне: правка строки README.md, `git commit -am`, `git push`<br>в оригинале: правка той же строки, `git commit -am`, `git pull` | `git pull` сообщает `CONFLICT (content): Merge conflict in README.md` |
| 2.10 Разрешение | правка README.md (удаление маркеров `<<<<<<<`, `=======`, `>>>>>>>`)<br>`git add README.md`<br>`git commit`, `git push` | коммит слияния с объединёнными изменениями |

Граф истории после выполнения: `git log --oneline --graph --all`
Ветки и история на GitHub: https://github.com/weyyuluv/rpp-labs/branches, https://github.com/weyyuluv/rpp-labs/network
