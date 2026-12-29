FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY exporter.py .

# Работаем не от root
RUN useradd --system --no-create-home exporter
USER exporter

# В контейнере слушаем все интерфейсы, чтобы Prometheus мог скрейпить
ENV EXPORTER_HOST=0.0.0.0 \
    EXPORTER_PORT=8000

EXPOSE 8000

# В slim-образе нет curl — healthcheck на чистом python
HEALTHCHECK --interval=15s --timeout=3s --start-period=5s --retries=2 \
  CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/metrics', timeout=2)"]

CMD ["python", "exporter.py"]
