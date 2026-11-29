"""Re-renders the lab's mini alert viewer for one attack, from the archived alerts.

The live viewer screenshots (evidence/screenshots/task4_*_alert_viewer.png) were taken at 1500 px
width, which prints far too small in an A4 report. This script runs the *unchanged* page builder
from siem-lab/wazuh-manager/alert_viewer.py on the alerts of one attack (sliced out of
evidence/alerts/alerts.json using evidence/alerts/attack_ranges.json) and writes the HTML page.
report/scripts/shot.js then photographs it at a narrow, print-friendly width.

Usage (from the repo root):  python3 report/scripts/render_viewer.py attack_A out.html
"""
import importlib.util
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
key, out = sys.argv[1], Path(sys.argv[2])

spec = importlib.util.spec_from_file_location("alert_viewer", ROOT / "siem-lab/wazuh-manager/alert_viewer.py")
viewer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(viewer)

start, end = json.loads((ROOT / "evidence/alerts/attack_ranges.json").read_text())[key]
lines = (ROOT / "evidence/alerts/alerts.json").read_text().splitlines()[start:end]
with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as tmp:
    tmp.write("\n".join(lines) + "\n")

viewer.ALERTS_FILE = tmp.name
page = viewer.PAGE.format(table=viewer.build_table())
page = page.replace('<meta http-equiv="refresh" content="5">', "")  # no auto-refresh in a static copy
out.write_text(page, encoding="utf-8")
print(f"{key}: {len(lines)} alerts -> {out}")
