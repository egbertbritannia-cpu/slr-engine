"""Local, deterministic HTTP responses for future offline tests."""

from collections import defaultdict, deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import threading
import time
from urllib.parse import urlsplit


class FakeServices:
    def __init__(self):
        self.routes = defaultdict(deque)
        self.requests = []
        self.active_generations = 0
        self.max_concurrent_generations = 0
        self.lock = threading.Lock()
        owner = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def handle_request(self):
                path = urlsplit(self.path).path
                length = int(self.headers.get("Content-Length", "0"))
                if length:
                    self.rfile.read(length)  # Do not keep prompts or secrets in logs.
                key = (self.command, path)
                with owner.lock:
                    owner.requests.append({"method": self.command, "path": path})
                    queue = owner.routes.get(key)
                    spec = queue.popleft() if queue else None
                    if path == "/api/generate":
                        owner.active_generations += 1
                        owner.max_concurrent_generations = max(owner.max_concurrent_generations, owner.active_generations)
                try:
                    if spec is None:
                        spec = {"status": 404, "json": {"error": "No fake response configured"}}
                    if spec.get("delay_seconds"):
                        time.sleep(spec["delay_seconds"])
                    body = spec.get("raw")
                    if body is None:
                        body = json.dumps(spec.get("json", {}), ensure_ascii=False)
                    data = body if isinstance(body, bytes) else body.encode("utf-8")
                    self.send_response(spec.get("status", 200))
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Content-Length", str(len(data)))
                    for name, value in spec.get("headers", {}).items():
                        self.send_header(name, value)
                    self.end_headers()
                    self.wfile.write(data)
                except (BrokenPipeError, ConnectionResetError):
                    pass
                finally:
                    if path == "/api/generate":
                        with owner.lock:
                            owner.active_generations -= 1

            do_GET = handle_request
            do_POST = handle_request

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)

    @property
    def url(self):
        return f"http://127.0.0.1:{self.server.server_port}"

    def enqueue(self, method, path, *responses):
        if not path.startswith("/") or "?" in path:
            raise ValueError("Fake routes must be paths without query strings.")
        with self.lock:
            self.routes[(method.upper(), path)].extend(responses)

    def start(self):
        self.thread.start()
        return self

    def close(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=5)
