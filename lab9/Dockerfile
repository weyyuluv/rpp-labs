# Образ веб-приложения: Python + зависимости + gunicorn
FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# Сначала только зависимости - слой кэшируется, пока requirements.txt не меняется
COPY requirements.txt .
RUN pip install --upgrade pip && pip install -r requirements.txt

# Код приложения
COPY . .
RUN chmod +x entrypoint.sh

# Работаем не от root
RUN useradd --create-home appuser && chown -R appuser /app
USER appuser

EXPOSE 8000
ENTRYPOINT ["./entrypoint.sh"]
CMD ["gunicorn", "bank_project.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "3", "--access-logfile", "-"]
