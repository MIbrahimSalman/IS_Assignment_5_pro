# SIEM lab — web-server: Juice Shop behind nginx + a brute-forceable sshd,
# all monitored by a Wazuh agent.
#
# Juice Shop's official image is distroless (no shell, no package manager), so
# it can't run sshd/nginx/the Wazuh agent itself. We therefore use it only as
# a source
#
# Node version pin: Juice Shop v20.4.0 declares engines "node 22 - 26";
# we pin Node 24.

ARG JUICE_SHOP_TAG=v20.4.0
FROM bkimminich/juice-shop:${JUICE_SHOP_TAG} AS juice-shop-payload

FROM node:24-slim
ARG WAZUH_VERSION=4.14.10
ARG WAZUH_AGENT_DEB=wazuh-agent_${WAZUH_VERSION}-1_amd64.deb

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y --no-install-recommends \
        openssh-server \
        nginx \
        rsyslog \
        supervisor \
        ca-certificates \
        curl \
        nano \
        procps \
    && rm -rf /var/lib/apt/lists/*

# ── Wazuh agent (version matches the manager's) ─────────────────────────────
RUN apt-get update \
    && curl -fsSL -o /tmp/${WAZUH_AGENT_DEB} \
        https://packages.wazuh.com/4.x/apt/pool/main/w/wazuh-agent/${WAZUH_AGENT_DEB} \
    && apt-get install -y --no-install-recommends /tmp/${WAZUH_AGENT_DEB} \
    && rm -f /tmp/${WAZUH_AGENT_DEB} \
    && rm -rf /var/lib/apt/lists/*

# Disable the SCA (CIS benchmark) module: its scan floods the alert view with
# hundreds of level-3/7 config alerts that would bury the real attacks
RUN sed -i '/<sca>/,/<\/sca>/ s|<enabled>yes</enabled>|<enabled>no</enabled>|' /var/ossec/etc/ossec.conf

# ── sshd: the brute-force target ─────────────────────────────────────────────
RUN mkdir -p /var/run/sshd \
    && echo 'root:toor' | chpasswd \
    && useradd -m -s /bin/bash student \
    && echo 'student:qwerty123' | chpasswd \
    && sed -i 's/^#\?PasswordAuthentication.*/PasswordAuthentication yes/' /etc/ssh/sshd_config

# ── Juice Shop payload extracted from the distroless image ──────────────────
COPY --from=juice-shop-payload /juice-shop /juice-shop

# ── nginx reverse proxy in front of Juice Shop ───────────────────────────────
RUN rm -f /etc/nginx/sites-enabled/default
COPY nginx.conf /etc/nginx/conf.d/default.conf

# ── supervisor manages sshd / rsyslog / nginx / Juice Shop ──────────────────
COPY supervisord.conf /etc/supervisor/conf.d/siem-lab.conf

COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

EXPOSE 22 80
ENTRYPOINT ["/entrypoint.sh"]
