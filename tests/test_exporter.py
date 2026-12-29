"""Unit-тесты: sample() с замоканным psutil и формат exposition-формата Prometheus."""

import importlib

from prometheus_client import generate_latest

import exporter


class FakeVM:
    """Заглушка psutil.virtual_memory()."""

    def __init__(self, percent):
        self.percent = percent


def patch_psutil(monkeypatch, cpu=0.0, ram=0.0):
    monkeypatch.setattr(exporter.psutil, "cpu_percent", lambda interval=None: cpu)
    monkeypatch.setattr(exporter.psutil, "virtual_memory", lambda: FakeVM(ram))


def test_sample_sets_cpu_and_ram(monkeypatch):
    patch_psutil(monkeypatch, cpu=42.5, ram=71.2)

    exporter.sample()

    assert exporter.registry.get_sample_value("cpu_usage_percent") == 42.5
    assert exporter.registry.get_sample_value("ram_usage_percent") == 71.2


def test_sample_overwrites_previous_value(monkeypatch):
    patch_psutil(monkeypatch, cpu=10, ram=20)
    exporter.sample()
    patch_psutil(monkeypatch, cpu=99, ram=1)
    exporter.sample()

    assert exporter.registry.get_sample_value("cpu_usage_percent") == 99
    assert exporter.registry.get_sample_value("ram_usage_percent") == 1


def test_exposition_format_help_and_type(monkeypatch):
    """Формат /metrics: HELP, TYPE gauge и значения — как требует Prometheus."""
    patch_psutil(monkeypatch, cpu=10, ram=20)
    exporter.sample()

    body = generate_latest(exporter.registry).decode()

    assert "# HELP cpu_usage_percent Загрузка CPU в процентах" in body
    assert "# TYPE cpu_usage_percent gauge" in body
    assert "# HELP ram_usage_percent Занятая оперативная память в процентах" in body
    assert "# TYPE ram_usage_percent gauge" in body
    assert "cpu_usage_percent 10.0" in body
    assert "ram_usage_percent 20.0" in body


def test_sample_with_zero_values(monkeypatch):
    """Нулевые показатели — валидный частый случай (простаивающая машина)."""
    patch_psutil(monkeypatch, cpu=0.0, ram=0.0)
    exporter.sample()

    assert exporter.registry.get_sample_value("cpu_usage_percent") == 0.0
    assert exporter.registry.get_sample_value("ram_usage_percent") == 0.0


def test_env_overrides_host_and_port(monkeypatch):
    """EXPORTER_HOST/EXPORTER_PORT читаются на импорте модуля."""
    monkeypatch.setenv("EXPORTER_HOST", "0.0.0.0")
    monkeypatch.setenv("EXPORTER_PORT", "9999")

    mod = importlib.reload(exporter)

    assert mod.HOST == "0.0.0.0"
    assert mod.PORT == 9999
    # reload с собственным реестром модуля не ломает дубли в глобальном REGISTRY
    assert mod.registry is not None
