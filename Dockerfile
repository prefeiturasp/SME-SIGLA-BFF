FROM python:3.12.9-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /code

COPY requirements/ requirements/
RUN pip install -r requirements/production.txt

COPY . .

EXPOSE 8001

CMD ["gunicorn", "config.wsgi:application", "--bind=0.0.0.0:8001", "-w", "2"]
