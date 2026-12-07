"""Start only the worker and Streamlit processes owned by an isolated run."""

import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import time
from urllib.error import URLError
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[2]


def available_port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


class TestApp:
    def __init__(self, data_dir, port, env):
        self.data_dir = Path(data_dir).resolve()
        allowed_roots = (Path(tempfile.gettempdir()).resolve(), (ROOT / "tmp").resolve())
        if not any(self.data_dir.is_relative_to(r) for r in allowed_roots) or not (self.data_dir / ".slr-test-isolated").is_file():
            raise ValueError("Test data must be a marked directory under the system temporary directory.")
        self.port = port
        self.env = os.environ.copy()
        self.env.pop("OPENALEX_API_KEY", None)
        self.env.update(env)
        self.env.pop("OPENALEX_API_KEY", None)
        for name in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy", "all_proxy"):
            self.env.pop(name, None)
        self.env["NO_PROXY"] = "127.0.0.1,localhost"
        self.env["no_proxy"] = "127.0.0.1,localhost"
        self.env["OPENALEX_API_KEY"] = "synthetic-offline-key"
        self.env["SLR_ENGINE_DATA"] = str(self.data_dir)
        self.env["SLR_OFFLINE_TEST"] = "1"
        self.env["PYTHONPATH"] = str(ROOT / "src")
        self.processes = []
        self.logs = []

    @property
    def url(self):
        return f"http://127.0.0.1:{self.port}"

    def start(self):
        self.data_dir.mkdir(parents=True, exist_ok=True)
        for name, args in (
            ("worker", [sys.executable, "-m", "slr_engine.core.worker"]),
            ("streamlit", [sys.executable, "-m", "streamlit", "run", str(ROOT / "src/slr_engine/ui/app.py"),
                           "--server.address", "127.0.0.1", "--server.port", str(self.port),
                           "--server.headless", "true", "--server.fileWatcherType", "none",
                           "--browser.gatherUsageStats", "false"]),
        ):
            log = (self.data_dir / f"{name}.log").open("w", encoding="utf-8")
            self.logs.append(log)
            process = subprocess.Popen(args, cwd=ROOT, env=self.env, stdout=log, stderr=subprocess.STDOUT)
            self.processes.append(process)
        # Cold imports and component registration can exceed 45s on a busy Windows host.
        deadline = time.monotonic() + 120
        while time.monotonic() < deadline:
            if any(process.poll() is not None for process in self.processes):
                raise RuntimeError("A test process exited; inspect logs.")
            try:
                with urlopen(self.url + "/_stcore/health", timeout=1) as response:
                    if response.status == 200:
                        return self
            except (OSError, URLError):
                time.sleep(0.2)
        raise TimeoutError("Streamlit did not become ready in 120 seconds.")

    def close(self):
        for process in reversed(self.processes):
            if process.poll() is None:
                process.terminate()
        for process in reversed(self.processes):
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=5)
        for log in self.logs:
            log.close()


def start_test_app(data_dir, port, env):
    app = TestApp(data_dir, port, env)
    try:
        return app.start()
    except BaseException:
        app.close()
        raise
