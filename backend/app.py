"""Standard-library web server for Running Route Finder."""

from __future__ import annotations

import json
import mimetypes
import os
import sys
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

from .routefinder.config import load_settings
from .routefinder.geocoding import build_geocoder
from .routefinder.models import SearchError
from .routefinder.network import build_network_loader
from .routefinder.service import RouteSearchService, safe_log

ROOT = Path(__file__).resolve().parents[1]
FRONTEND = ROOT / "frontend"

settings = load_settings()
service = RouteSearchService(settings, build_geocoder(settings), build_network_loader(settings))


class Handler(BaseHTTPRequestHandler):
    server_version = "RunningRouteFinder/0.1"

    def do_OPTIONS(self) -> None:
        self._send_response(HTTPStatus.NO_CONTENT, b"", "text/plain")

    def do_GET(self) -> None:
        if self.path == "/healthz":
            self._json(
                {
                    "ok": True,
                    "version": settings.app_version,
                    "environment": settings.app_env,
                    "geocodingProvider": settings.geocoding_provider,
                    "networkProvider": settings.network_provider,
                }
            )
            return
        if self.path == "/api/version":
            self._json({"version": settings.app_version, "environment": settings.app_env})
            return
        if self.path == "/api/config":
            self._json({"defaults": service.defaults()})
            return
        self._serve_static()

    def do_POST(self) -> None:
        if self.path != "/api/routes/search":
            self._json_error(SearchError("NOT_FOUND", "Endpoint not found.", 404))
            return
        try:
            payload = self._read_json()
            response, timings = service.search(payload)
            print(safe_log("route_search", timings), flush=True)
            self._json(response)
        except SearchError as exc:
            print(safe_log("route_search_error", {"code": exc.code, "status": exc.status}), flush=True)
            self._json_error(exc)
        except Exception as exc:
            print(safe_log("unhandled_error", {"type": type(exc).__name__}), flush=True)
            self._json_error(SearchError("SERVER_ERROR", "Something went wrong while searching for routes.", 500))

    def log_message(self, fmt: str, *args: Any) -> None:
        print(safe_log("http_request", {"path": self.path, "message": fmt % args}), flush=True)

    def _read_json(self) -> dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length) if length else b"{}"
        try:
            data = json.loads(raw.decode("utf-8"))
        except json.JSONDecodeError as exc:
            raise SearchError("INVALID_JSON", "Request body must be valid JSON.", 422) from exc
        if not isinstance(data, dict):
            raise SearchError("INVALID_REQUEST", "Request body must be a JSON object.", 422)
        return data

    def _serve_static(self) -> None:
        path = self.path.split("?", 1)[0]
        if path in {"", "/"}:
            file_path = FRONTEND / "index.html"
        else:
            clean = path.lstrip("/")
            file_path = (FRONTEND / clean).resolve()
            if not str(file_path).startswith(str(FRONTEND.resolve())) or not file_path.exists():
                file_path = FRONTEND / "index.html"

        if not file_path.exists():
            self._json_error(SearchError("NOT_FOUND", "Frontend assets are missing.", 404))
            return
        content_type = mimetypes.guess_type(file_path.name)[0] or "application/octet-stream"
        cache = "public, max-age=3600" if file_path.name != "index.html" else "no-cache"
        self._send_response(HTTPStatus.OK, file_path.read_bytes(), content_type, {"Cache-Control": cache})

    def _json(self, payload: dict[str, Any], status: int = 200) -> None:
        body = json.dumps(payload).encode("utf-8")
        self._send_response(HTTPStatus(status), body, "application/json")

    def _json_error(self, error: SearchError) -> None:
        self._json({"error": error.to_dict()}, error.status)

    def _send_response(
        self,
        status: HTTPStatus,
        body: bytes,
        content_type: str,
        extra_headers: dict[str, str] | None = None,
    ) -> None:
        self.send_response(status.value)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", self._cors_origin())
        self.send_header("Access-Control-Allow-Methods", "GET,POST,OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        for key, value in (extra_headers or {}).items():
            self.send_header(key, value)
        self.end_headers()
        if body:
            self.wfile.write(body)

    def _cors_origin(self) -> str:
        origin = self.headers.get("Origin")
        if origin and origin in settings.allowed_origins:
            return origin
        return settings.allowed_origins[0] if settings.allowed_origins else "*"


def main() -> None:
    port = int(os.getenv("PORT", str(settings.port)))
    host = os.getenv("HOST", "0.0.0.0" if settings.is_production else "127.0.0.1")
    server = ThreadingHTTPServer((host, port), Handler)
    print(safe_log("server_started", {"host": host, "port": port, "environment": settings.app_env}), flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print(safe_log("server_stopped", {"reason": "keyboard_interrupt"}), flush=True)
    finally:
        server.server_close()


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(safe_log("startup_failed", {"type": type(exc).__name__, "message": str(exc)}), file=sys.stderr, flush=True)
        raise
