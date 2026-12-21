"""Local launcher. Production uses academy.wsgi."""

import os
import subprocess
import sys
from pathlib import Path

if __name__ == "__main__":
    if os.getenv("ACADEMY_ENV", "local") != "local":
        raise SystemExit("Use academy.wsgi in production.")
    root = Path(__file__).resolve().parent
    (root / "documents").mkdir(exist_ok=True)
    steps = [["migrate"]]
    if not (root / "db.sqlite3").exists():
        steps.append(["starter_course"])
    for args in [*steps, ["runserver", "127.0.0.1:8765"]]:
        subprocess.run([sys.executable, "manage.py", *args], cwd=root, check=True)
