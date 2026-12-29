# prometheus_exporter

Экспортёр метрик хоста для Prometheus на Python: загрузка CPU и занятая оперативная память. Снимает показания раз в секунду через `psutil` и отдаёт их в формате Prometheus по HTTP.

```
exporter.py (psutil → Gauge) ──► :8000/metrics ──► Prometheus (scrape) ──► Grafana (дашборд, алерты)
```

## Метрики

| Метрика | Тип | Описание |
| --- | --- | --- |
| `cpu_usage_percent` | gauge | Загрузка CPU, % (`psutil.cpu_percent`) |
| `ram_usage_percent` | gauge | Занятая оперативная память, % (`psutil.virtual_memory`) |

Настройка переменными окружения: `EXPORTER_HOST` (по умолчанию `127.0.0.1`; `0.0.0.0` — если Prometheus в контейнере) и `EXPORTER_PORT` (`8000`).

## Дашборд

Поднимается `docker compose up -d --build` — Grafana сама забирает источник данных и этот дашборд через provisioning:

![Дашборд Grafana: CPU, RAM и статус экспортёра](docs/grafana-dashboard.png)

## Быстрый старт

### Docker Compose: экспортёр + Prometheus + Grafana

```bash
docker compose up -d --build
```

- экспортёр: <http://localhost:8000/metrics>
- Prometheus: <http://localhost:9090> → **Status → Targets**: оба таргета (`prometheus`, `pc_exporter`) должны быть `UP`
- Grafana: <http://localhost:3000> (admin/admin) — дашборд «Хост: CPU и RAM» и источник данных загружаются автоматически через provisioning

### Образ на Docker Hub

Готовый образ без сборки — [hub.docker.com/r/fdorichev/prometheus_exporter](https://hub.docker.com/r/fdorichev/prometheus_exporter):

```bash
docker run -d --name pc_exporter -p 8000:8000 fdorichev/prometheus_exporter
curl -s http://localhost:8000/metrics | grep -E '^(cpu_usage|ram_usage)'
```

Теги: `latest`, `1.0.0`.

> Fedora/podman: SELinux требует флаг `:Z` у файловых монтирований. Для podman-compose добавьте `:Z` к volume-путям конфигов, либо запустите контейнеры вручную с `--network-alias exporter` (DNS-имя = имя контейнера).

### Локально без Docker

```bash
python3 -m pip install --user -r requirements.txt
python3 exporter.py
# в соседнем терминале:
curl -s http://127.0.0.1:8000/metrics | grep -E '^(cpu_usage|ram_usage)'
```

Запуск Prometheus рядом (бинарник из [релизов](https://github.com/prometheus/prometheus/releases) или `dnf install golang-github-prometheus`):

```bash
prometheus --config.file=prometheus.yml --storage.tsdb.path=data
```

Конфиг скрейпит сам Prometheus и экспортёр на `localhost:8000` (job `pc_exporter`).

### Как systemd-сервис

Отдельный пользователь, venv и системный юнит (`deploy/prometheus-exporter.service`):

```bash
sudo useradd --system --home /opt/prometheus_exporter --create-home prometheus-exporter
cd /opt/prometheus_exporter && sudo -u prometheus-exporter python3 -m venv .venv
sudo -u prometheus-exporter .venv/bin/pip install -r requirements.txt
# скопируйте exporter.py, requirements.txt и deploy/prometheus-exporter.service (см. файл)
sudo cp deploy/prometheus-exporter.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now prometheus-exporter
journalctl -u prometheus-exporter -f
```

## Алерты

В `docker/alerts.yml` (проверено `promtool check rules`):

| Алерт | Условие | Ждёт | Severity |
| --- | --- | --- | --- |
| `HostCpuHigh` | `cpu_usage_percent > 80` | 5 мин | warning |
| `HostRamHigh` | `ram_usage_percent > 90` | 5 мин | warning |
| `PcExporterDown` | `up{job="pc_exporter"} == 0` | 1 мин | critical |

## Тесты и линт

```bash
python3 -m pip install -r requirements-dev.txt
ruff check .
pytest -v
```

Покрыто: `sample()` на моках `psutil`, формат exposition (`# HELP`/`# TYPE gauge`/значения), перезапись значений, нулевые показатели, переменные окружения и end-to-end smoke-тест: реальный процесс экспортёра отдаёт `/metrics` по HTTP.

CI (GitHub Actions) на каждый push/PR: `ruff` + `pytest` + сборка Docker-образа.

## Структура

```
├── exporter.py                 # экспортёр: psutil → Gauge → HTTP /metrics
├── tests/                      # pytest: unit + end-to-end smoke
├── requirements.txt            # prometheus_client, psutil
├── requirements-dev.txt       # + pytest, ruff
├── Dockerfile                  # python:3.12-slim, non-root, HEALTHCHECK
├── docker-compose.yml         # экспортёр + Prometheus + Grafana
├── prometheus.yml              # конфиг для локального запуска без Docker
├── docker/
│   ├── prometheus.yml          # конфиг Prometheus для compose-сети
│   ├── alerts.yml              # правила алертов
│   └── grafana/                # provisioning: источник + дашборд
├── deploy/
│   └── prometheus-exporter.service  # systemd-юнит
└── .github/workflows/ci.yml    # ruff + pytest + docker build
```

## Идеи для развития

- метрики диска (`psutil.disk_usage`), сети (`psutil.net_io_counters`), температуры
- Alertmanager с уведомлениями в Telegram
- Node Exporter рядом — для сравнения с собственными метриками
