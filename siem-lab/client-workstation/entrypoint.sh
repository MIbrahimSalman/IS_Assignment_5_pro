#!/bin/bash
# SIEM lab entrypoint for the client-workstation container.
# Enrolls with the manager (if WAZUH_MANAGER is set) and starts the agent.

set -u

WAZUH_MANAGER="${WAZUH_MANAGER:-}"
OSSEC_CONF=/var/ossec/etc/ossec.conf

if [ -n "$WAZUH_MANAGER" ]; then
    sed -i -E "s|<address>[^<]*</address>|<address>${WAZUH_MANAGER}</address>|g" "$OSSEC_CONF"

    if [ ! -s /var/ossec/etc/client.keys ]; then
        echo "[siem-lab] enrolling agent with manager at ${WAZUH_MANAGER}..."
        ok=0
        for _ in $(seq 1 12); do
            if /var/ossec/bin/agent-auth -m "$WAZUH_MANAGER" >/dev/null 2>&1; then
                ok=1
                break
            fi
            echo "[siem-lab] manager not ready yet, retrying in 5s..."
            sleep 5
        done
        if [ "$ok" -eq 0 ]; then
            echo "[siem-lab] WARNING: could not enroll with ${WAZUH_MANAGER}."
        fi
    fi
else
    echo "[siem-lab] WAZUH_MANAGER not set — agent will stay un-enrolled (lab task #1)."
fi

/var/ossec/bin/wazuh-control start || echo "[siem-lab] WARNING: wazuh-control start failed."

echo "[siem-lab] client-workstation ready. Sensitive files: /home/student/Documents/sensitive-files"
# Keep the container alive.
exec tail -f /var/ossec/logs/wazuh-agent.log /dev/null
