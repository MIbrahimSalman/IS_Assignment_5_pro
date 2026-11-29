# SIEM lab — Wazuh manager (manager only, no indexer/dashboard)
# Official image + the ready-made ransomware local rule + the mini alert viewer.
ARG WAZUH_VERSION=4.14.10
FROM wazuh/wazuh-manager:${WAZUH_VERSION}

ARG WAZUH_VERSION
LABEL lab.siem.description="SIEM learning lab - Wazuh manager with ransomware rule and mini alert viewer"

# Ready-made local rule
# Replaces the stock (empty) local_rules.xml shipped with the manager.
COPY ransomware_rule.xml /var/ossec/etc/rules/local_rules.xml
RUN chown wazuh:wazuh /var/ossec/etc/rules/local_rules.xml \
    && chmod 640 /var/ossec/etc/rules/local_rules.xml

# ── Mini alert viewer as a native s6 service ─────────────────────────────────
# The official image runs under s6-overlay (entrypoint /init), so we add the
# viewer alongside the built-in services (filebeat, ossec-logs) instead of
# replacing the entrypoint.
COPY alert_viewer.py /usr/local/bin/alert_viewer.py
COPY alert-viewer-service.run /etc/services.d/alert-viewer/run
RUN chmod 755 /usr/local/bin/alert_viewer.py /etc/services.d/alert-viewer/run \
    && if ! command -v python3 >/dev/null 2>&1; then \
         apt-get update && apt-get install -y --no-install-recommends python3 \
         && rm -rf /var/lib/apt/lists/*; \
       fi \
    && if command -v dnf >/dev/null 2>&1; then dnf -y install nano && dnf clean all; \
       else apt-get update && apt-get install -y --no-install-recommends nano \
            && rm -rf /var/lib/apt/lists/*; fi

# Disable the bundled filebeat s6 service: this lab has no indexer to ship
# alerts to (alerts live in /var/ossec/logs/alerts/ and the mini viewer).
# Also disable the manager's own SCA module — its CIS-benchmark scan floods
# the alert view with hundreds of config alerts
RUN touch /etc/services.d/filebeat/down \
    && sed -i '/<sca>/,/<\/sca>/ s|<enabled>yes</enabled>|<enabled>no</enabled>|' /var/ossec/etc/ossec.conf

# Keep the official s6 entrypoint (/init) untouched.
