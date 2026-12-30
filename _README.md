---
title: "Prometheus Exporter"
type: project
status: active
updated: 2026-12-29
summary: "Python host metrics exporter for Prometheus with Docker Compose, Grafana, and alerts."
---
# Prometheus Exporter
## Purpose
Python exporter that reports host CPU load and RAM usage for Prometheus. Includes tests, Dockerfile, Compose stack with Prometheus and Grafana, alerts, and systemd unit.
## Status
Active. Portfolio-ready; image published on Docker Hub.
## Start Here
- [Project documentation](README.md) — metrics, quick start, Docker, alerts, tests.
## Key Docs
- [README](README.md)
- `exporter.py` — exporter implementation.
- `docker-compose.yml` — exporter, Prometheus, and Grafana stack.
- `docker/alerts.yml` — Prometheus alert rules.
## Canonical and Generated
- Canonical source: this directory.
- Not indexed: `__pycache__`, `.pytest_cache`, `.ruff_cache`, build artifacts.
- Docker image: <https://hub.docker.com/r/fdorichev/prometheus_exporter>
## Related
- [SRE Preparation for T-Bank](../sre-tbank/_README.md)
- [Projects](../_README.md)
## Last Reviewed
2026-12-29
