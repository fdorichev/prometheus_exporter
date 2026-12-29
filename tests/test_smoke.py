"""End-to-end smoke-тест: реальный процесс экспортёра отдаёт /metrics по HTTP."""

import os
import signal
import subprocess
import sys
import time
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 18123  # отдельный порт, чтобы не пересекаться с запущенным экспортёром


def test_http_endpoint_serves_metrics():
    env = {**os.environ, "EXPORTER_HOST": "127.0.0.1", "EXPORTER_PORT": str(PORT)}
    proc = subprocess.Popen(
        [sys.executable, os.path.join(ROOT, "exporter.py")],
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    try:
        deadline = time.time() + 15
        last_err = None
        while time.time() < deadline:
            if proc.poll() is not None:
                out, err = proc.communicate(timeout=5)
                raise AssertionError(f"exporter died early:\n{out.decode()}\n{err.decode()}")
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{PORT}/metrics", timeout=2) as resp:
                    body = resp.read().decode()
                assert resp.status == 200
                assert resp.headers["Content-Type"].startswith("text/plain")
                assert "# TYPE cpu_usage_percent gauge" in body
                assert "# TYPE ram_usage_percent gauge" in body
                assert "cpu_usage_percent" in body
                assert "ram_usage_percent" in body
                return
            except Exception as e:  # сервер ещё не поднялся — пробуем дальше
                last_err = e
                time.sleep(0.5)
        raise AssertionError(f"exporter did not come up in 15s: {last_err}")
    finally:
        proc.send_signal(signal.SIGINT)
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=5)
