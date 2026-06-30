# prometheus_exporter
Простой скрипт на Python, который следит за загрузкой процессора и оперативной памяти в Linux и передаёт эти данные в Prometheus

* **exporter.py** — сам скрипт на Python.
* **prometheus.yml** — файл настроек.

## Как запустить на Linux:
1. Ставим библиотеки: **pip install prometheus_client psutil**
2. Запускаем скрипт: **python3 exporter.py**
3. Запускаем Prometheus: **./prometheus --config.file=prometheus.yml**
4. Смотрим графики в браузере: **http://localhost:9090**
