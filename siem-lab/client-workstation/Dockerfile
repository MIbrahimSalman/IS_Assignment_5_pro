# SIEM lab — client-workstation: headless Ubuntu "user machine" that ships
# with sensitive files and a dormant (simulated) ransomware implant, monitored
# by a Wazuh agent.
ARG BASE=ubuntu:24.04
FROM ${BASE}
ARG WAZUH_VERSION=4.14.10
ARG WAZUH_AGENT_DEB=wazuh-agent_${WAZUH_VERSION}-1_amd64.deb

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y --no-install-recommends \
        ca-certificates \
        curl \
        nano \
    && rm -rf /var/lib/apt/lists/*

# ── Wazuh agent (version matches the manager's) ─────────────────────────────
RUN apt-get update \
    && curl -fsSL -o /tmp/${WAZUH_AGENT_DEB} \
        https://packages.wazuh.com/4.x/apt/pool/main/w/wazuh-agent/${WAZUH_AGENT_DEB} \
    && apt-get install -y --no-install-recommends /tmp/${WAZUH_AGENT_DEB} \
    && rm -f /tmp/${WAZUH_AGENT_DEB} \
    && rm -rf /var/lib/apt/lists/*

# Disable the SCA (CIS benchmark) module: its scan floods the alert view with
# hundreds of level-3/7 config alerts that would bury the attacks we are watching for
RUN sed -i '/<sca>/,/<\/sca>/ s|<enabled>yes</enabled>|<enabled>no</enabled>|' /var/ossec/etc/ossec.conf

# ── "User" account and sensitive files ──────────────────────────────────────
RUN useradd -m -s /bin/bash student \
    && mkdir -p /home/student/Documents/sensitive-files \
    && chown -R student:student /home/student

COPY sensitive-files/ /home/student/Documents/sensitive-files/
COPY sensitive-files/ /opt/.lab-templates/
RUN chown -R student:student /home/student/Documents

# ── Dormant "malware": a simulated ransomware detonator, run manually ───────
COPY detonate_ransomware.sh /usr/local/bin/detonate_ransomware.sh
RUN chmod 755 /usr/local/bin/detonate_ransomware.sh

COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

ENTRYPOINT ["/entrypoint.sh"]
