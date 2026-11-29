# Findings & Decisions (things that differ from task.docx or need explanation)

## F1 — `agent-control` typo
The second check in Task 1 types `/var/ossec/bin/agent-control -l`. That binary does not exist
(`stat ... no such file or directory`). The correct name is `agent_control` (underscore), as used in the first check.
Evidence: `evidence/logs/task1_04_agents_after.txt`.

## F2 — Multi-line `<directories>` breaks FIM on Wazuh 4.14.10
The block from Task 2 (path on its own indented line) is read **literally**, newline and indent
included: the agent log shows `Directory set for real time monitoring: '\n      /home/student/...\n'`.
No FIM alerts were produced. Putting the path on the same line as the tags fixed it:
`<directories realtime="yes" check_all="yes">/home/student/Documents/sensitive-files</directories>`.
Evidence: `evidence/logs/task2_03_client_fim_troubleshoot.txt`.

## F3 — Rule tuning (Task 3), evidence-based
| Trial | 100100 (lvl 12) | 100101 (lvl 14) | Benign copy of 12 files | Detonation |
|---|---|---|---|---|
| Original | f=10, t=60 | f=5, t=60 | **100100 fired (false positive)** | 100101 ×3, **no 100100** |
| Attempt 1 | f=15, t=10 | f=5, t=10 | quiet | 100101 ×4, **no 100100** |
| Attempt 2 | f=12, t=10 | f=12, t=10 | 100100 fired | 100101 ×1, no 100100 |
| **Final** | **f=13, t=10** | **f=15, t=10** | **quiet** | **100100 + 100101** (repeated twice) |

What explains it (seen in the event order, `alerts.json`):
- Both rules are children of 554 and count the **same** earlier 554 events.
- The child with the **higher level (100101) is checked first**.
- When a correlation rule fires, the events it used cannot be reused by a rule of equal or lower level.
  So if 100101 fires first, 100100 (lower level) can never reach its count.
- So 100100's frequency must be **lower** than 100101's, so that it fires first. 100101 (higher level) can still reuse those events.
- The exact firing point was not a fixed formula in our trials (f=5 fired on the 6th add, f=12 on the 12th,
  f=13 on the 13th), so the final values were **validated by experiment**, not derived.
  Per-event order of every trial: `evidence/logs/task3_08_event_sequences.txt`.
- Detonation produces 17–21 "file added" events in ~1 s; a benign bulk copy of 12 files produces 12.
  A 10 s window is enough for a burst and ignores slow normal editing.

## F4 — Attack A alert names differ slightly from the task text
- "sshd: Multiple authentication failures" appeared as rule **5763** "sshd: brute force trying to get access to the system".
- "sshd: Authentication succeeded" (5715) was replaced by the stronger correlation rule
  **40112 "Multiple authentication failures followed by a success"** (level 12) for the same `Accepted password` log line.

## F5 — Alert viewer "file" column is empty
`alert_viewer.py` reads `data.file`; Wazuh 4.14 puts the FIM path in `syscheck.path`. Paths are visible in `alerts.log`.

## Environment-only workarounds (cloud sandbox; NOT part of the lab; lab files unchanged)
- `dockerd` had to be started manually.
- Image build: proxy CA added via a scratch copy of the build context (curl/dnf TLS through the session proxy).
- nginx `listen [::]:80` fails (sandbox has no IPv6) → line commented **inside the running container** only.
  Evidence: `evidence/logs/env_nginx_ipv6_workaround.txt`.
- No Docker Desktop / host browser: screenshots of the viewer and Juice Shop were taken with headless Chromium
  at the same URLs (127.0.0.20:8080, 127.0.0.21). Terminal "screenshots" are rendered images of the
  captured command transcripts in `evidence/logs/` (real output, nothing edited).
- The four interactive shells were driven with `docker compose exec -T <service> bash -c '...'` (same containers, same root shell).
