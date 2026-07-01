import json
import mimetypes
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

from . import db, router
from .errors import ApiError

ROOT_DIR = Path(__file__).resolve().parents[1]
FRONTEND_DIR = ROOT_DIR / "frontend"


class MentalMathHandler(BaseHTTPRequestHandler):
    server_version = "MentalMathForge/0.1"

    def do_GET(self):
        if self.path.startswith("/api/"):
            self._handle_api("GET")
            return
        self._serve_static()

    def do_POST(self):
        if self.path.startswith("/api/"):
            self._handle_api("POST")
            return
        self._send_json({"error": "Not found."}, status=404)

    def _handle_api(self, method):
        try:
            payload = self._read_json_body() if method == "POST" else None
            data = router.dispatch(method, self.path, payload)
            self._send_json(data)
        except ApiError as exc:
            self._send_json({"error": exc.message}, status=exc.status)
        except json.JSONDecodeError:
            self._send_json({"error": "Invalid JSON."}, status=400)
        except Exception as exc:
            self.log_error("Unhandled API error: %s", exc)
            self._send_json({"error": "Internal server error."}, status=500)

    def _read_json_body(self):
        content_length = int(self.headers.get("Content-Length", "0"))
        if content_length == 0:
            return {}
        raw = self.rfile.read(content_length)
        return json.loads(raw.decode("utf-8"))

    def _send_json(self, data, status=200):
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _serve_static(self):
        parsed_path = urlparse(self.path).path
        relative = unquote(parsed_path.lstrip("/")) or "index.html"
        if relative.endswith("/"):
            relative += "index.html"

        candidate = (FRONTEND_DIR / relative).resolve()
        if not str(candidate).startswith(str(FRONTEND_DIR.resolve())):
            self.send_error(403)
            return
        if not candidate.exists() or not candidate.is_file():
            candidate = FRONTEND_DIR / "index.html"

        content_type = mimetypes.guess_type(candidate.name)[0] or "application/octet-stream"
        body = candidate.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        return


def run(host="127.0.0.1", port=8000):
    db.init_db()
    httpd = ThreadingHTTPServer((host, port), MentalMathHandler)
    print(f"Mental Math Forge running at http://{host}:{port}")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping Mental Math Forge.")
    finally:
        httpd.server_close()
