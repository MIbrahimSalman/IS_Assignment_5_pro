# IS Assignment 5 — Intrusion Detection and SIEM Alerts (Wazuh)

Lab: a four-container network (Wazuh manager, web-server with Juice Shop, client-workstation, attacker).
We enroll the Wazuh agents, configure log collection and file monitoring, tune a ransomware correlation rule,
run three attacks (SSH brute force, SQL injection, simulated ransomware) and document the SIEM alerts.

**Deliverable:** [`report/main.pdf`](report/main.pdf) (source: [`report/main.tex`](report/main.tex)).

## Folder structure

```
.
├── task.docx                 # original assignment sheet (unchanged)
├── siem-lab/                 # lab files as provided; only .env edited (Task 1: WAZUH_MANAGER=wazuh-manager)
├── report/
│   ├── main.tex              # LaTeX source of the report
│   ├── main.pdf              # compiled report (the deliverable)
│   ├── figures/              # generated figures (terminal renders, charts, alert-viewer renders)
│   └── scripts/              # scripts that build every figure from evidence/
│       ├── build_figures.sh  # rebuild all figures
│       ├── render_terminal.js, shot.js, render_viewer.py, make_charts.py
├── evidence/                 # raw proof from the lab run (29 Nov 2026, Wazuh 4.14.10)
│   ├── logs/                 # verbatim command transcripts, one file per step (taskN_*.txt)
│   ├── alerts/               # complete alerts.json / alerts.log from the manager + per-attack line ranges
│   ├── config/               # final ossec.conf of both agents, tuned local_rules.xml
│   └── screenshots/          # live browser screenshots (alert viewer, Juice Shop)
└── docs/context/             # context files for continuing the work
    ├── TASK.md               # condensed task requirements
    ├── PROGRESS.md           # what was done, step by step, with results
    └── FINDINGS.md           # deviations from the task sheet, tuning experiments, environment workarounds
```

## Key results

| Attack | Key correlation alerts observed |
|---|---|
| A — SSH brute force | 5763 (lvl 10) brute force, 40112 (lvl 12) failures followed by a success |
| B — SQL injection | 31103 ×9, 31152 (lvl 10) multiple SQLi from same IP, 31122 ×18 HTTP 500 |
| C — Ransomware | 100100 (lvl 12) and 100101 (lvl 14), after tuning to 13/10 s and 15/10 s |

Findings versus the task sheet (details in `docs/context/FINDINGS.md`):
- `agent-control` is a typo; the binary is `agent_control`.
- The multi-line `<directories>` block breaks FIM on Wazuh 4.14.10; it works when written on one line.
- The default ransomware thresholds gave a false alarm on a benign 12-file copy, and 100100 never fired during the detonation.

## Rebuild the report

```bash
bash report/scripts/build_figures.sh
```

```bash
cd report && pdflatex main.tex && pdflatex main.tex && pdflatex main.tex
```

Needs: Node with Playwright/Chromium, Python 3 with matplotlib, and TeX Live (pdflatex).
