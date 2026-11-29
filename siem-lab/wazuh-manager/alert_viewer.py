#!/usr/bin/env python3
"""
Mini alert viewer for the SIEM lab, no dependencies.

Serves an auto-refreshing HTML table that tails the manager's
/var/ossec/logs/alerts/alerts.json (newline-delimited JSON alerts).

Convenience only: `docker exec -it wazuh-manager tail -f
/var/ossec/logs/alerts/alerts.log` works just as well.
"""
import json
import html
import os
import re
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ALERTS_FILE = "/var/ossec/logs/alerts/alerts.json"
PORT = 8080
MAX_ALERTS = 100

PAGE = """<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<meta http-equiv="refresh" content="5">
<title>SIEM lab — alerts</title>
<style>
  body {{ font-family: system-ui, sans-serif; margin: 1.5em; background:#111; color:#ddd; }}
  h1 {{ font-size: 1.2em; }}
  table {{ border-collapse: collapse; width: 100%; font-size: 0.85em; }}
  th, td {{ border: 1px solid #444; padding: 4px 8px; text-align: left; vertical-align: top; }}
  th {{ background: #222; }}
  tr:nth-child(even) td {{ background: #1a1a1a; }}
  .lvl {{ font-weight: bold; }}
  .l-high {{ color: #ff5555; }}
  .l-mid  {{ color: #ffcc44; }}
  .l-low  {{ color: #66dd88; }}
  .muted {{ color: #888; }}
</style>
</head>
<body>
<h1>SIEM lab — live Wazuh alerts <span class="muted">(auto-refresh 5s)</span></h1>
{table}
</body>
</html>
"""


def esc(v):
    return html.escape(str(v)) if v is not None else ""


def fmt_ts(raw):
    """'2026-11-18T05:12:39.259+0000' -> '2026-11-18 05:12:39 UTC'."""
    if not raw:
        return ""
    s = str(raw).strip()
    s = s.replace("+0000", "+00:00").replace("Z", "+00:00")
    s = re.sub(r"\.(\d{3})\d*", r".\1", s)  # trim sub-milliseconds
    try:
        dt = datetime.fromisoformat(s)
        return dt.strftime("%Y-%m-%d %H:%M:%S UTC")
    except ValueError:
        return s


def read_alerts():
    if not os.path.exists(ALERTS_FILE):
        return None
    lines = []
    try:
        with open(ALERTS_FILE, "rb") as f:
            f.seek(0, os.SEEK_END)
            size = f.tell()
            f.seek(max(0, size - 2_000_000))  # read at most the last ~2 MB
            for raw in f.read().decode("utf-8", "replace").splitlines():
                raw = raw.strip()
                if not raw:
                    continue
                try:
                    lines.append(json.loads(raw))
                except json.JSONDecodeError:
                    continue
    except OSError:
        return None
    return lines[-MAX_ALERTS:]


def build_table():
    alerts = read_alerts()
    if alerts is None:
        return '<p class="muted">No alerts file yet — waiting for the first alert…</p>'
    if not alerts:
        return ('<p class="muted">Alerts file exists but is empty — no alerts '
                'yet. Run the attacks, then wait a few seconds.</p>')
    rows = []
    for a in reversed(alerts):  # newest first
        rule = a.get("rule", {})
        agent = a.get("agent", {})
        level = rule.get("level", 0)
        cls = "l-high" if level >= 10 else ("l-mid" if level >= 6 else "l-low")
        data = a.get("data", {})
        # 'location' is where the event came from: the log file path for
        # collected logs, or a module name ('syscheck') for FIM events.
        source = a.get("location", "")
        # 'file' is only present on file-integrity (FIM) events.
        fim_path = data.get("file", "")
        rows.append(
            "<tr><td>{ts}</td><td class='lvl {c}'>{lvl}</td>"
            "<td>{rid}</td><td>{desc}</td>"
            "<td><b>{agent}</b></td><td>{loc}</td><td>{path}</td></tr>".format(
                ts=esc(fmt_ts(a.get("timestamp", ""))),
                c=cls, lvl=level,
                rid=esc(rule.get("id", "")),
                desc=esc(rule.get("description", "")),
                agent=esc(agent.get("name", "-")),
                loc=esc(source),
                path=esc(fim_path),
            ))
    return (
        "<table><tr><th>time</th><th>level</th><th>rule id</th>"
        "<th>description</th><th>agent (machine)</th><th>source</th><th>file</th></tr>"
        + "".join(rows) + "</table>"
    )


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        body = PAGE.format(table=build_table()).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):  # keep the manager's logs quiet
        pass


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
