"""prometheus_exporter — экспортёр метрик CPU и RAM для Prometheus.

Снимает показания раз в секунду и отдаёт их в формате Prometheus
по HTTP: http://$EXPORTER_HOST:$EXPORTER_PORT/metrics

Переменные окружения:
    EXPORTER_HOST — адрес, на котором слушать (по умолчанию 127.0.0.1;
                    0.0.0.0 — если Prometheus работает в контейнере)
    EXPORTER_PORT — порт (по умолчанию 8000)
"""

import os
import time

import psutil
from prometheus_client import CollectorRegistry, Gauge, start_http_server

HOST = os.environ.get("EXPORTER_HOST", "127.0.0.1")
PORT = int(os.environ.get("EXPORTER_PORT", "8000"))

# Свой реестр вместо глобального REGISTRY: метрики не смешиваются
# с другими prometheus_client-объектами в процессе (и в тестах проще).
registry = CollectorRegistry()
cpu_metric = Gauge("cpu_usage_percent", "Загрузка CPU в процентах", registry=registry)
ram_metric = Gauge("ram_usage_percent", "Занятая оперативная память в процентах", registry=registry)


def sample():
    """Снимает показания psutil и обновляет метрики."""
    cpu_metric.set(psutil.cpu_percent(interval=None))
    ram_metric.set(psutil.virtual_memory().percent)


def main():
    # Первый неблокирующий вызов cpu_percent только инициализирует
    # счётчики psutil, поэтому делаем холостой замер и секунду ждём
    # до первой осмысленной пробы.
    psutil.cpu_percent(interval=None)
    time.sleep(1)
    sample()

    start_http_server(PORT, addr=HOST, registry=registry)
    print(f"exporter started on http://{HOST}:{PORT}/metrics. Ctrl+C to stop", flush=True)

    while True:
        time.sleep(1)
        sample()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nexporter stopped")
