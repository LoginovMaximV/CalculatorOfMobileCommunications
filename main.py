"""
Запуск графического калькулятора тарифов.

    python main.py
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
for p in (SRC, ROOT):
    s = str(p)
    if s not in sys.path:
        sys.path.insert(0, s)

from gui.app import run_app  # noqa: E402


if __name__ == "__main__":
    run_app(tariffs_path=ROOT / "tariffs.json")
