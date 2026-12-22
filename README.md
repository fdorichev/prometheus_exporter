# prometheus_exporter

Простой экспортёр метрик для Prometheus на Python: следит за загрузкой процессора и оперативной памяти в Linux и отдаёт их по HTTP.

## Метрики

| Метрика | Описание |
| --- | --- |
| `cpu_usage_percent` | Загрузка CPU, % (системная, `psutil.cpu_percent`) |
| `ram_usage_percent` | Занятая оперативная память, % (`psutil.virtual_memory().percent`) |

Экспортёр слушает `http://127.0.0.1:8000/metrics` и обновляет значения раз в секунду. Адрес и порт можно переопределить переменными окружения `EXPORTER_HOST` и `EXPORTER_PORT` (например, `EXPORTER_HOST=0.0.0.0`, если Prometheus работает в контейнере).

## Файлы

- `exporter.py` — экспортёр на Python.
- `prometheus.yml` — пример конфигурации Prometheus: скрейпит сам Prometheus (`localhost:9090`) и экспортёр (`localhost:8000`, job `pc_exporter`).

## Запуск на Fedora / Linux

1. Поставь зависимости (в Fedora 44 `psutil` уже стоит в системе):

   ```bash
   python3 -m pip install --user prometheus_client psutil
   # или из репозиториев Fedora:
   sudo dnf install python3-psutil python3-prometheus_client
   ```

2. Запусти экспортёр:

   ```bash
   python3 exporter.py
   ```

3. Проверь метрики в соседнем терминале:

   ```bash
   curl -s http://127.0.0.1:8000/metrics | grep -E '^(cpu_usage|ram_usage)'
   ```

4. Установи и запусти Prometheus. Вариант с бинарником из официального релиза:

   ```bash
   # скачай prometheus-<версия>.linux-amd64.tar.gz со страницы
   # https://github.com/prometheus/prometheus/releases и распакуй
   ./prometheus --config.file=prometheus.yml --storage.tsdb.path=data
   ```

   Или из репозиториев Fedora (пакет ставит бинарник `prometheus`):

   ```bash
   sudo dnf install golang-github-prometheus
   prometheus --config.file="$PWD/prometheus.yml" --storage.tsdb.path=data
   ```

   Второй вариант не трогает системный `/etc/prometheus/prometheus.yml`. Если пакетный `prometheus.service` уже запущен, он занимает порт 9090 — либо останови его, либо запускай бинарник на другом порту (`--web.listen-address=:9091`).

5. Открой <http://localhost:9090>:
   - **Status → Targets** — оба таргета (`prometheus` и `pc_exporter`) должны быть `UP`;
   - на вкладке **Query** проверь `cpu_usage_percent` и `ram_usage_percent`.

## Автозапуск экспортёра (опционально, systemd user)

Создай `~/.config/systemd/user/prometheus-exporter.service`:

```ini
[Unit]
Description=CPU and RAM Prometheus exporter

[Service]
ExecStart=/usr/bin/python3 %h/путь/к/exporter.py
Restart=on-failure

[Install]
WantedBy=default.target
```

Затем:

```bash
systemctl --user daemon-reload
systemctl --user enable --now prometheus-exporter.service
systemctl --user status prometheus-exporter.service
```
