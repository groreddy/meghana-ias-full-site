import json
import mimetypes
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit


ROOT = Path(__file__).resolve().parent
DOCUMENTS = ROOT / "documents"
FORMATS = {".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", ".txt",
           ".csv", ".odt", ".ods", ".odp", ".rtf", ".png", ".jpg", ".jpeg"}
STATIC = {"/index.html", "/styles.css", "/site.js",
          "/assets/exam-cover.png", "/assets/meghana-ias-logo.png"}


def document_info(path):
    relative = path.relative_to(DOCUMENTS)
    if (path.suffix.lower() not in FORMATS
            or any(part.startswith((".", "~")) for part in relative.parts)
            or not path.resolve().is_relative_to(DOCUMENTS)
            or not path.is_file()):
        return None
    modified = path.stat().st_mtime_ns
    return {
        "name": relative.as_posix(),
        "url": f"/download/{quote(relative.as_posix())}?v={modified}",
    }


class SiteHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def send_head(self):
        route = urlsplit(self.path).path
        if route == "/api/documents":
            try:
                entries = []
                for path in DOCUMENTS.rglob("*"):
                    try:
                        info = document_info(path)
                    except FileNotFoundError:
                        continue
                    if info:
                        entries.append(info)
                entries.sort(key=lambda info: info["name"].casefold())
                body = json.dumps(entries, ensure_ascii=False).encode("utf-8")
            except OSError:
                self.send_error(503, "Document library temporarily unavailable")
                return None
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            return BytesIO(body)

        if route.startswith("/download/"):
            relative = unquote(route.removeprefix("/download/"))
            if any(not part or part == ".." or any(c in part for c in "\\:\x00")
                   for part in relative.split("/")):
                self.send_error(404)
                return None
            path = DOCUMENTS / relative
            try:
                if document_info(path):
                    document = path.open("rb")
                    self.send_response(200)
                    self.send_header("Content-Type", mimetypes.guess_type(path.name)[0] or "application/octet-stream")
                    self.send_header("Content-Disposition", "attachment; filename*=UTF-8''" + quote(path.name, safe=""))
                    self.send_header("Cache-Control", "no-store")
                    self.send_header("X-Content-Type-Options", "nosniff")
                    self.end_headers()
                    return document
            except OSError:
                pass
            self.send_error(404)
            return None

        if route == "/":
            self.path = "/index.html"
        elif route not in STATIC:
            self.send_error(404)
            return None
        return super().send_head()


if __name__ == "__main__":
    DOCUMENTS.mkdir(exist_ok=True)
    with ThreadingHTTPServer(("127.0.0.1", 8765), SiteHandler) as server:
        print("Open http://127.0.0.1:8765 in your browser.", flush=True)
        print(f"Add or update study files in {DOCUMENTS}", flush=True)
        server.serve_forever()
