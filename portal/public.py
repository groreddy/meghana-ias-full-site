"""Legacy public resources. Private uploads are never scanned here."""

from pathlib import Path
from urllib.parse import quote

from django.conf import settings
from django.http import FileResponse, Http404, JsonResponse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_safe

FORMATS = {
    ".pdf",
    ".doc",
    ".docx",
    ".xls",
    ".xlsx",
    ".ppt",
    ".pptx",
    ".txt",
    ".csv",
    ".odt",
    ".ods",
    ".odp",
    ".rtf",
    ".png",
    ".jpg",
    ".jpeg",
}


def info(path):
    root = settings.PUBLIC_DOCS
    relative = path.relative_to(root)
    if (
        path.suffix.lower() not in FORMATS
        or any(
            part.startswith((".", "~")) or "\\" in part or ":" in part
            for part in relative.parts
        )
        or not path.resolve().is_relative_to(root)
        or not path.is_file()
    ):
        return None
    return {
        "name": relative.as_posix(),
        "url": f"/download/{quote(relative.as_posix())}?v={path.stat().st_mtime_ns}",
    }


@require_safe
@never_cache
def documents(request):
    try:
        entries = []
        for path in settings.PUBLIC_DOCS.rglob("*"):
            try:
                item = info(path)
            except FileNotFoundError:
                continue
            if item:
                entries.append(item)
        return JsonResponse(
            sorted(entries, key=lambda e: e["name"].casefold()), safe=False
        )
    except OSError:
        return JsonResponse({"error": "Library unavailable"}, status=503)


@require_safe
@never_cache
def download(request, name):
    if (
        Path(name).is_absolute()
        or ".." in name.split("/")
        or "\x00" in name
        or "\\" in name
        or ":" in name
    ):
        raise Http404
    path = settings.PUBLIC_DOCS / name
    try:
        if info(path):
            return FileResponse(path.open("rb"), as_attachment=True)
    except OSError:
        pass
    raise Http404


@require_safe
def asset(request, name):
    return FileResponse((settings.BASE_DIR / name).open("rb"))
