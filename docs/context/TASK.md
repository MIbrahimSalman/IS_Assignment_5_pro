# Task Summary (source: `task.docx`)

**Assignment 5 — Intrusion Detection and SIEM Alerts (Wazuh)**

## Lab topology
Four Docker containers on one network (defined in `siem-lab/compose.yaml`):

| Container            | Role                                              | Host binding        |
|----------------------|---------------------------------------------------|---------------------|
| `wazuh-manager`      | Stripped-down Wazuh SIEM (manager only, no GUI)   | 127.0.0.20 (1514, 1515, 8080 alert viewer) |
| `web-server`         | Juice Shop behind nginx + sshd, Wazuh agent       | 127.0.0.21 (80, 2222->22) |
| `client-workstation` | User PC with sensitive files, Wazuh agent         | –                   |
| `attacker`           | hydra, sqlmap, curl                               | –                   |

## Attacks tested
- **A** SSH brute force (hydra, 25 passwords, real one = `qwerty123`) → web-server
- **B** SQL injection on Juice Shop search (`/rest/products/search?q=`) — curl burst + sqlmap
- **C** Simulated ransomware on client-workstation (`/home/student/Documents/sensitive-files`)

## Tasks (numbering must be mirrored in the report)
0. **Setup** — extract lab; macOS-only loopback alias command.
1. **Enroll the agents** — `docker compose up -d`; check `agent_control -l` (none);
   set `WAZUH_MANAGER=wazuh-manager` in `.env`; `docker compose up -d` again; wait 30 s;
   recheck → both agents Active; open 4 shells (`docker compose exec <svc> bash`).
2. **Configure log collection & FIM**
   - web-server: add `<localfile>` syslog `/var/log/auth.log` to `ossec.conf`, restart agent.
   - client-workstation: add `<directories realtime="yes" check_all="yes">` for sensitive-files inside `<syscheck>`, restart agent.
3. **Study/adjust rules** — `local_rules.xml` rules 100100 (freq 10 / 60 s, sid 554) and
   100101 (freq 5 / 60 s, `.locked`). Tune frequency/timeframe if needed; restart manager.
4. **Run attacks, watch alerts** — viewer `http://127.0.0.20:8080/` or `tail -f alerts.log`.
   - A expected: sshd auth failed, "Multiple authentication failures", "Authentication succeeded".
   - B expected: 31103 "SQL injection attempt", 31152 "Multiple SQL injection attempts…", plus "Web server 500 error code".
   - C expected: 550/554 flood, then 100100 and 100101.
- **Wrap-up** — exit shells, `docker compose down`.

## Deliverables
1. Detailed document with screenshots of every task and of the SIEM alerts.
2. Brief conceptual answer: detecting **data exfiltration** of the sensitive-files folder over the network
   (agent config + server rule changes; concept only).

## Report formatting rules (from "STEPS FOR THE DOCUMENT" in task.docx)
- LaTeX `article`, 11pt, a4paper; listed core packages; compile + visually inspect every page.
- Do not invent or drop content; plain language; define terms on first use.
- Semantic colour palette defined in preamble (≤5 accents + neutral + bg), one high-saturation accent only.
- Figures only where useful; captions state the takeaway; all referenced; booktabs tables; listings for code.
- Sections mirror the task numbering. Title placeholders `\TODO{Name}` if name/ID not supplied.
- Deliver `.tex` + `.pdf`, then ≤6-bullet summary.
