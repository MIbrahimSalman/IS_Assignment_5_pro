#!/bin/bash
# SIEM lab entrypoint for the web-server container.
#
# 1. If WAZUH_MANAGER is set , enroll against the manager's
#    authd (port 1515) and point the agent at it.
# 2. Start the Wazuh agent daemons.
# 3. Hand over to supervisord, which runs rsyslog, sshd, nginx and Juice Shop.

set -u

WAZUH_MANAGER="${WAZUH_MANAGER:-}"
OSSEC_CONF=/var/ossec/etc/ossec.conf

if [ -n "$WAZUH_MANAGER" ]; then
    # Point the agent's <server><address> at the manager service name.
    sed -i -E "s|<address>[^<]*</address>|<address>${WAZUH_MANAGER}</address>|g" "$OSSEC_CONF"

    # Enroll once per container lifetime (client.keys persists across
    # container *restarts*, so don't re-auth if we already have a key).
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

echo "[siem-lab] starting services (rsyslog, sshd, nginx, juice-shop)..."
exec /usr/bin/supervisord -n -c /etc/supervisor/supervisord.conf
