---
title: "Prometheus Exporter"
type: project
status: active
updated: 2026-12-29
summary: "Python host metrics exporter for Prometheus that serves CPU usage and RAM usage with Docker, Grafana, and alerting support."
---

# Prometheus Exporter

Host metrics exporter for Prometheus in Python: CPU load and used RAM. It samples once per second via `psutil` and serves the readings in Prometheus format over HTTP.

```
exporter.py (psutil → Gauge) ──► :8000/metrics ──► Prometheus (scrape) ──► Grafana (dashboard, alerts)
```

## Metrics

| Metric | Type | Description |
| --- | --- | --- |
| `cpu_usage_percent` | gauge | CPU usage, % (`psutil.cpu_percent`) |
| `ram_usage_percent` | gauge | Used RAM, % (`psutil.virtual_memory`) |

Configuration via environment variables: `EXPORTER_HOST` (default `127.0.0.1`; use `0.0.0.0` if Prometheus is in a container) and `EXPORTER_PORT` (`8000`).

## Dashboard

Start with `docker compose up -d --build` — Grafana automatically loads the data source and this dashboard through provisioning:

![Grafana dashboard: CPU, RAM, and exporter status](docs/grafana-dashboard.png)

## Quick Start

### Docker Compose: exporter + Prometheus + Grafana

```bash
docker compose up -d --build
```

- exporter: <http://localhost:8000/metrics>
- Prometheus: <http://localhost:9090> → **Status → Targets**: both targets (`prometheus`, `pc_exporter`) should be `UP`
- Grafana: <http://localhost:3000> (admin/admin) — the “Host: CPU and RAM” dashboard and data source are loaded automatically through provisioning

### Docker Hub image

A ready-made image with no build — [hub.docker.com/r/fdorichev/prometheus_exporter](https://hub.docker.com/r/fdorichev/prometheus_exporter):

```bash
docker run -d --name pc_exporter -p 8000:8000 fdorichev/prometheus_exporter
curl -s http://localhost:8000/metrics | grep -E '^(cpu_usage|ram_usage)'
```

Tags: `latest`, `1.0.0`.

> Fedora/podman: SELinux requires the `:Z` flag on file mounts. For podman-compose, add `:Z` to the config volume paths, or run the containers manually with `--network-alias exporter` (DNS name = container name).

### Local without Docker

```bash
python3 -m pip install --user -r requirements.txt
python3 exporter.py
# in another terminal:
curl -s http://127.0.0.1:8000/metrics | grep -E '^(cpu_usage|ram_usage)'
```

Running Prometheus alongside (binary from [releases](https://github.com/prometheus/prometheus/releases) or `dnf install golang-github-prometheus`):

```bash
prometheus --config.file=prometheus.yml --storage.tsdb.path=data
```

The config scrapes Prometheus itself and the exporter at `localhost:8000` (job `pc_exporter`).

### As a systemd service

A dedicated user, a venv, and a system unit (`deploy/prometheus-exporter.service`):

```bash
sudo useradd --system --home /opt/prometheus_exporter --create-home prometheus-exporter
cd /opt/prometheus_exporter && sudo -u prometheus-exporter python3 -m venv .venv
sudo -u prometheus-exporter .venv/bin/pip install -r requirements.txt
# copy exporter.py, requirements.txt, and deploy/prometheus-exporter.service (see the file)
sudo cp deploy/prometheus-exporter.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now prometheus-exporter
journalctl -u prometheus-exporter -f
```

## Alerts

In `docker/alerts.yml` (verified with `promtool check rules`):

| Alert | Condition | For | Severity |
| --- | --- | --- | --- |
| `HostCpuHigh` | `cpu_usage_percent > 80` | 5 min | warning |
| `HostRamHigh` | `ram_usage_percent > 90` | 5 min | warning |
| `PcExporterDown` | `up{job="pc_exporter"} == 0` | 1 min | critical |

## Tests and lint

```bash
python3 -m pip install -r requirements-dev.txt
ruff check .
pytest -v
```

Covered: `sample()` with `psutil` mocks, exposition format (`# HELP`/`# TYPE gauge`/values), value overwrite, zero readings, environment variables, and an end-to-end smoke test: a real exporter process serves `/metrics` over HTTP.

CI (GitHub Actions) on every push/PR: `ruff` + `pytest` + Docker image build.

## Structure

```
├── exporter.py                 # exporter: psutil → Gauge → HTTP /metrics
├── tests/                      # pytest: unit + end-to-end smoke
├── requirements.txt            # prometheus_client, psutil
├── requirements-dev.txt       # + pytest, ruff
├── Dockerfile                  # python:3.12-slim, non-root, HEALTHCHECK
├── docker-compose.yml         # exporter + Prometheus + Grafana
├── prometheus.yml              # config for local run without Docker
├── docker/
│   ├── prometheus.yml          # Prometheus config for the compose network
│   ├── alerts.yml              # alert rules
│   └── grafana/                # provisioning: data source + dashboard
├── deploy/
│   └── prometheus-exporter.service  # systemd unit
└── .github/workflows/ci.yml    # ruff + pytest + docker build
```

## Ideas for development

- disk metrics (`psutil.disk_usage`), network metrics (`psutil.net_io_counters`), temperature
- Alertmanager with Telegram notifications
- Node Exporter alongside — for comparison with your own metrics
