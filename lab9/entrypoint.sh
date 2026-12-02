#!/bin/sh
# Подготовка приложения перед запуском gunicorn
set -e

echo "Применение миграций..."
python manage.py migrate --noinput

echo "Сбор статических файлов..."
python manage.py collectstatic --noinput

if [ "${LOAD_DEMO:-0}" = "1" ]; then
    echo "Загрузка демонстрационных данных..."
    python manage.py load_demo
fi

exec "$@"
