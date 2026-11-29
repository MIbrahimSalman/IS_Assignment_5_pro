# SIEM lab — attacker container: hydra, sqlmap, curl.
ARG BASE=ubuntu:24.04
FROM ${BASE}

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y --no-install-recommends \
        hydra \
        sqlmap \
        curl \
        sshpass \
        openssh-client \
        netcat-openbsd \
        iputils-ping \
    && rm -rf /var/lib/apt/lists/* \
    && apt-get clean

COPY wordlist.txt /opt/attacks/wordlist.txt
COPY scripts/ /opt/attacks/
RUN chmod +x /opt/attacks/*.sh

WORKDIR /opt/attacks
# Compose keeps the container alive with `sleep infinity`
