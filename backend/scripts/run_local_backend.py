from __future__ import annotations

from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / ".deps2"))
sys.path.insert(0, str(ROOT / "backend"))

from uvicorn import run  # noqa: E402


if __name__ == "__main__":
    run("app.main:app", host="127.0.0.1", port=8000)

