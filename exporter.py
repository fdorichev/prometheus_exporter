import time
import psutil
from prometheus_client import start_http_server, Gauge

cpu_metric = Gauge("cpu_usage_percent", "cpu в процентах")
ram_metric = Gauge("ram_usage_percent", "ram в процентах")

def main():
    start_http_server(8000)
    print("exporter started on port 8000. ctrl+c to stop")

    while True:
        cpu = psutil.cpu_percent(interval=1)
        ram = psutil.virtual_memory().percent
        cpu_metric.set(cpu)
        ram_metric.set(ram)
        time.sleep(1)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nexporter stopped")
