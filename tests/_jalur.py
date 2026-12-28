"""_jalur.py — lokasi script untuk uji. Script produksi tersebar di scripts/<kelompok>/,
sedangkan uji ada di tests/; modul ini satu-satunya tempat yang tahu petanya.
  import _jalur            semua folder script masuk sys.path (import nama modul seperti biasa)
  _jalur.S("render.py")    jalur absolut satu script, untuk subprocess"""
import os, sys

TESTS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(TESTS)
SCRIPTS = os.path.join(ROOT, "scripts")
FOLDER = [SCRIPTS] + sorted(os.path.join(SCRIPTS, d) for d in os.listdir(SCRIPTS)
                            if os.path.isdir(os.path.join(SCRIPTS, d)) and d != "__pycache__")
for _d in reversed(FOLDER + [TESTS]):
    if _d not in sys.path: sys.path.insert(0, _d)


def S(nama):
    """Jalur absolut scripts/**/<nama>; FileNotFoundError bila tidak ada."""
    for d in FOLDER:
        p = os.path.join(d, nama)
        if os.path.isfile(p): return p
    raise FileNotFoundError(f"scripts/**/{nama}")
