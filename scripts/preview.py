"""Serve only generated public pages and their assets on loopback."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit
import mimetypes

ROOT = Path(__file__).resolve().parents[1]
PAGES = {
    "index.html", "publications.html", "experience.html", "honors.html",
    "services.html", "teaching.html", "blog.html",
    "blog/how-to-build-a-remote-sensing-paper-website.html",
    "blog/how-to-build-a-remote-sensing-paper-website-zh.html",
}


class PreviewHandler(SimpleHTTPRequestHandler):
    def do_GET(self):
        relative = unquote(urlsplit(self.path).path).lstrip("/") or "index.html"
        target = (ROOT / relative).resolve()
        allowed_page = relative in PAGES
        allowed_asset = target.is_relative_to(ROOT / "assets") and target.is_file()
        if not (allowed_page or allowed_asset) or not target.is_file():
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", mimetypes.guess_type(target)[0] or "application/octet-stream")
        self.send_header("Content-Length", str(target.stat().st_size))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(target.read_bytes())

    def do_HEAD(self):
        self.send_error(405)

    def log_message(self, format, *args):
        pass


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 8765), PreviewHandler).serve_forever()
