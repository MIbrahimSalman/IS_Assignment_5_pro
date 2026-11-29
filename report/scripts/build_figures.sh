#!/bin/bash
# Rebuilds every generated figure of the report from the evidence/ folder.
# Run from the repository root:  bash report/scripts/build_figures.sh
# Needs: node + playwright (Chromium), python3 + matplotlib.
set -euo pipefail
R="node report/scripts/render_terminal.js"
E=evidence/logs
F=report/figures
TMP=$(mktemp -d)
mkdir -p "$F"

# 1. Terminal images (verbatim transcripts; optional line ranges, omissions are marked in the image)
$R $E/task1_01_compose_up.txt                $F/t1_compose_up.png    "host — siem-lab/"
$R $E/task1_02_agents_before.txt             $F/t1_agents_before.png "host — siem-lab/"
$R $E/task1_03_env_recreate.txt              $F/t1_env_recreate.png  "host — siem-lab/"
$R $E/task1_04_agents_after.txt              $F/t1_agents_after.png  "host — siem-lab/"
$R $E/task2_01_webserver_agent.txt           $F/t2_webserver.png     "root@web-server"
$R $E/task2_02_client_agent.txt              $F/t2_client.png        "root@client-workstation" "1-17,23-23,37-43"
$R $E/task2_03_client_fim_troubleshoot.txt   $F/t2_fim_fix.png       "root@client-workstation / root@wazuh-manager" "1-13,27-47"
$R $E/task3_02_noise_default.txt             $F/t3_noise_default.png "root@client-workstation / root@wazuh-manager"
$R $E/task3_07_final_rules.txt              $F/t3_final_rules.png   "root@wazuh-manager"
$R $E/task4_A_01_attacker.txt                $F/t4a_attacker.png     "root@attacker"
$R $E/task4_A_03_alerts_log.txt              $F/t4a_alerts_log.png   "root@wazuh-manager" "23-43"
$R $E/task4_B_01_attacker.txt                $F/t4b_attacker.png     "root@attacker" "1-9,30-34,50-60"
$R $E/task4_B_03_alerts_log.txt              $F/t4b_alerts_log.png   "root@wazuh-manager" "1-11,31-41"
$R $E/task4_C_01_client.txt                  $F/t4c_client.png       "root@client-workstation" "1-6,67-97"
$R $E/task4_C_03_alerts_log.txt              $F/t4c_alerts_log.png   "root@wazuh-manager"
$R $E/wrapup_compose_down.txt                $F/wrapup.png           "host — siem-lab/"

# 2. Alert viewer re-rendered from archived alerts (lab's own alert_viewer.py), top rows only
for k in A B C; do python3 report/scripts/render_viewer.py attack_$k "$TMP/viewer_$k.html"; done
ROWS=18 WAIT=300 node report/scripts/shot.js "file://$TMP/viewer_A.html" $F/viewer_A.png 800 1000
ROWS=20 WAIT=300 node report/scripts/shot.js "file://$TMP/viewer_B.html" $F/viewer_B.png 800 1000
ROWS=18 WAIT=300 node report/scripts/shot.js "file://$TMP/viewer_C.html" $F/viewer_C.png 800 1000

# 3. Data charts
python3 report/scripts/make_charts.py
rm -rf "$TMP"
