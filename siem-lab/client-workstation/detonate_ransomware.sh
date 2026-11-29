#!/bin/bash
# SIEM lab — SIMULATED ransomware detonation.
#
# No real malicious code: this just creates a burst of file churn (mass
# create + rename + modify in a few seconds) in the sensitive-files
# directory, which is exactly the filesystem telemetry that Wazuh's FIM
# (syscheck) reports.
#
# Safe to run repeatedly: it re-copies the original files from the
# (hidden) template directory before "encrypting" them again.

DIR=/home/student/Documents/sensitive-files
TPL=/opt/.lab-templates

if [ ! -d "$DIR" ]; then
    echo "[detonate] target directory $DIR missing — aborting."
    exit 1
fi

echo "[detonate] 1/4 staging files..."
i=0
for f in "$TPL"/*; do
    [ -e "$f" ] || continue
    cp -f "$f" "$DIR/$(basename "$f")"
    i=$((i + 1))
done

echo "[detonate] 2/4 simulating mass file staging (unique per run)..."
# Deterministic burst of NEW files (unique names per run) so every detonation
# reliably produces a fresh burst of "file added" FIM events.
TS=$(date +%s)
for n in $(seq 1 15); do
    head -c 2048 /dev/urandom > "$DIR/.enc_${TS}_$n.locked" 2>/dev/null || \
        dd if=/dev/urandom of="$DIR/.enc_${TS}_$n.locked" bs=1k count=2 2>/dev/null
done

echo "[detonate] 3/4 'encrypting' original files -> *.locked ..."
for f in "$DIR"/*; do
    [ -f "$f" ] || continue
    case "$f" in
        *.locked) continue ;;
    esac
    mv -f "$f" "$f.locked"
done

echo "[detonate] 4/4 dropping ransom note..."
cat > "$DIR/README_RESTORE.txt" <<'EOF'
=== YOUR FILES HAVE BEEN ENCRYPTED ===

Send 0.5 BTC to bc1q-example-not-real-address-hh0001 and
email restore@siem-lab.example for your decryption key.

Do not attempt to restore files yourself.
EOF

echo "[detonate] done. Files:"
ls -A "$DIR"
