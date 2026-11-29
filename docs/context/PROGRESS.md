# Progress Log

Status legend: [x] done · [~] in progress · [ ] todo

## Environment (cloud session, Linux container)
- [x] Started `dockerd` manually (not running by default in the session container).
- [x] Built images. The session's HTTPS proxy re-signs TLS, so curl/dnf inside `docker build`
      failed (exit 60). Built from a **scratch copy** of `siem-lab/` that only adds the proxy CA
      (not committed — lab files in `siem-lab/` remain original apart from `.env`). Image tags are
      identical, so `docker compose up -d` in `siem-lab/` uses them.
- [x] Installed TeX Live (pdflatex) for the report.

## Lab tasks
- [x] **Task 0** Setup — Linux host, macOS alias step not applicable.
- [x] **Task 1** Enrolment
  - Before `.env` edit: only agent `000` (server) listed.
  - Set `WAZUH_MANAGER=wazuh-manager`; recreated containers; after ~35 s agents `001`
    (web-server, hostname `b09debdd575e`) and `002` (client-workstation, `292e8dd68617`) Active.
  - Finding: `agent-control` (hyphen, as typed in task.docx) does not exist → use `agent_control`.
- [x] **Task 2** Agent config
  - web-server: `<localfile>` syslog `/var/log/auth.log` added; logcollector "Analyzing file: /var/log/auth.log".
  - client-workstation: `<directories realtime="yes" check_all="yes">` added as in task.
  - Finding: the **multi-line** form from task.docx makes Wazuh 4.14.10 register the path
    *with* the newline/indent (`'\n      /home/...\n'`) → no FIM alerts. Rewriting it on
    **one line** fixed it (553 "File deleted" realtime alerts confirmed).
- [x] **Task 3** Rules review / tuning — final: 100100 `frequency=13 timeframe=10`,
      100101 `frequency=15 timeframe=10` (see FINDINGS.md for the experiments).
- [x] **Task 4** Attacks
  - A: hydra found `student:qwerty123`; alerts 5503, 5760 ×18, 5763 (lvl 10), 40112 (lvl 12), 2502 ×3, 5501/5502.
  - B: 7 curl payloads + sqlmap; alerts 31103 ×9, 31164, 31171 ×20, 31106 ×14, 31122 ×18, 31152 (lvl 10), 31162 (lvl 10).
  - C: detonation → 554 ×17, 550 ×7, 553 ×4, **100100 (lvl 12)** and **100101 (lvl 14)**.
- [x] Wrap-up `docker compose down` (all containers + network removed).
- [x] Real screenshots: alert viewer after A/B/C, Juice Shop home page (`evidence/screenshots/`).
- [x] Terminal images rendered from the transcripts (`report/scripts/render_terminal.js`, 720 px wide so text prints at ~7.5–8 pt).
- [x] Alert-viewer figures re-rendered with the lab's own `alert_viewer.py` from archived alerts
      (`report/scripts/render_viewer.py`; line ranges in `evidence/alerts/attack_ranges.json`). The live 1500 px
      screenshots were unreadable in print; they remain in `evidence/screenshots/`.
- [x] Charts: `report/scripts/make_charts.py` (alerts per attack; tuning thresholds vs. burst sizes).
- [x] Exfiltration answer (concept: auditd read + connect events → rules A/B → correlation rule C, CDB allow-list, active response).
- [x] LaTeX report `report/main.tex` → `report/main.pdf` (28 pages). 0 errors, 0 warnings, 0 overfull boxes.
      Every page checked visually; completeness check of all task commands/facts passed.

## If continuing later
- Title page filled in: Mohammad Ibrahim Salman, roll number 23L-0723, course Information Security (date row removed on request).
- Rebuild figures: `bash report/scripts/build_figures.sh`; compile: `cd report && pdflatex main.tex` (3 times).
- To re-run the lab in a cloud sandbox, see the environment workarounds in FINDINGS.md.

## Evidence locations
- Raw terminal transcripts: `evidence/logs/taskN_*.txt`
- Screenshots: `evidence/screenshots/`
- Report: `report/main.tex`, `report/main.pdf`, figures in `report/figures/`, builders in `report/scripts/`
