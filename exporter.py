import os
import time

import psutil
from prometheus_client import Gauge, start_http_server

HOST = os.environ.get("EXPORTER_HOST", "127.0.0.1")
PORT = int(os.environ.get("EXPORTER_PORT", "8000"))

cpu_metric = Gauge("cpu_usage_percent", "Загрузка CPU в процентах")
ram_metric = Gauge("ram_usage_percent", "Занятая оперативная память в процентах")


def sample():
    cpu_metric.set(psutil.cpu_percent(interval=None))
    ram_metric.set(psutil.virtual_memory().percent)


def main():
    # The first non-blocking call only primes psutil, so take one real sample first.
    psutil.cpu_percent(interval=None)
    time.sleep(1)
    sample()

    start_http_server(PORT, addr=HOST)
    print(f"exporter started on http://{HOST}:{PORT}/metrics. Ctrl+C to stop", flush=True)

    while True:
        time.sleep(1)
        sample()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nexporter stopped")
