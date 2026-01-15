FROM kalilinux/kali-rolling:latest

LABEL description="Shalance AI Agent Penetration Testing Environment - Advanced Security Testing with White Box Support"

# Configure apt for better reliability in CI
RUN echo 'Acquire::Retries "3";' > /etc/apt/apt.conf.d/80-retries && \
    echo 'Acquire::http::Timeout "30";' >> /etc/apt/apt.conf.d/80-retries && \
    echo 'Acquire::https::Timeout "30";' >> /etc/apt/apt.conf.d/80-retries

RUN apt-get update && \
    apt-get install -y kali-archive-keyring sudo && \
    apt-get update && \
    apt-get upgrade -y

RUN useradd -m -s /bin/bash pentester && \
    usermod -aG sudo pentester && \
    echo "pentester ALL=(ALL) NOPASSWD:ALL" >> /etc/sudoers

RUN mkdir -p /home/pentester/configs \
             /home/pentester/wordlists \
             /home/pentester/output \
             /home/pentester/scripts \
             /home/pentester/tools \
             /home/pentester/source_code \
             /app/runtime \
             /app/tools \
             /app/certs && \
    chown -R pentester:pentester /app/certs /home/pentester/tools /home/pentester/source_code

# ============================================
# CORE SYSTEM TOOLS
# ============================================
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    wget curl git vim nano unzip tar \
    apt-transport-https ca-certificates gnupg lsb-release \
    build-essential software-properties-common \
    gcc libc6-dev pkg-config libpcap-dev libssl-dev \
    python3 python3-pip python3-dev python3-venv python3-setuptools \
    golang-go \
    net-tools dnsutils whois \
    jq parallel ripgrep grep \
    less man-db procps htop \
    iproute2 iputils-ping netcat-traditional \
    nmap ncat ndiff \
    sqlmap nuclei subfinder naabu ffuf \
    nodejs npm pipx \
    libcap2-bin \
    gdb \
    tmux screen \
    libnss3 libnspr4 libdbus-1-3 libatk1.0-0 libatk-bridge2.0-0 libcups2 libdrm2 libatspi2.0-0 \
    libxcomposite1 libxdamage1 libxfixes3 libxrandr2 libgbm1 libxkbcommon0 libpango-1.0-0 libcairo2 libasound2t64 \
    fonts-unifont fonts-noto-color-emoji fonts-freefont-ttf fonts-dejavu-core ttf-bitstream-vera \
    libnss3-tools

# Set nmap capabilities for non-root scanning
RUN setcap cap_net_raw,cap_net_admin,cap_net_bind_service+eip $(which nmap)

# ============================================
# CERTIFICATES SETUP
# ============================================
USER pentester
RUN openssl ecparam -name prime256v1 -genkey -noout -out /app/certs/ca.key && \
    openssl req -x509 -new -key /app/certs/ca.key \
    -out /app/certs/ca.crt \
    -days 3650 \
    -subj "/C=US/ST=CA/O=Security Testing/CN=Testing Root CA" \
    -addext "basicConstraints=critical,CA:TRUE" \
    -addext "keyUsage=critical,digitalSignature,keyEncipherment,keyCertSign" && \
    openssl pkcs12 -export \
    -out /app/certs/ca.p12 \
    -inkey /app/certs/ca.key \
    -in /app/certs/ca.crt \
    -passout pass:"" \
    -name "Testing Root CA" && \
    chmod 644 /app/certs/ca.crt && \
    chmod 600 /app/certs/ca.key && \
    chmod 600 /app/certs/ca.p12

USER root
RUN cp /app/certs/ca.crt /usr/local/share/ca-certificates/ca.crt && \
    update-ca-certificates

# ============================================
# PYTHON ENVIRONMENT SETUP
# ============================================
RUN curl -sSL https://install.python-poetry.org | POETRY_HOME=/opt/poetry python3 - && \
    ln -s /opt/poetry/bin/poetry /usr/local/bin/poetry && \
    chmod +x /usr/local/bin/poetry && \
    python3 -m venv /app/venv && \
    chown -R pentester:pentester /app/venv /opt/poetry

# ============================================
# GO SECURITY TOOLS
# ============================================
USER pentester
WORKDIR /tmp

RUN go install -v github.com/projectdiscovery/httpx/cmd/httpx@latest && \
    go install -v github.com/projectdiscovery/katana/cmd/katana@latest && \
    go install -v github.com/projectdiscovery/cvemap/cmd/vulnx@latest && \
    go install -v github.com/jaeles-project/gospider@latest && \
    go install -v github.com/projectdiscovery/interactsh/cmd/interactsh-client@latest && \
    go install -v github.com/tomnomnom/gf@latest && \
    go install -v github.com/tomnomnom/waybackurls@latest && \
    go install -v github.com/lc/gau/v2/cmd/gau@latest && \
    go install -v github.com/hahwul/dalfox/v2@latest && \
    go install -v github.com/projectdiscovery/dnsx/cmd/dnsx@latest && \
    go install -v github.com/projectdiscovery/uncover/cmd/uncover@latest && \
    go install -v github.com/projectdiscovery/chaos-client/cmd/chaos@latest && \
    go install -v github.com/projectdiscovery/notify/cmd/notify@latest && \
    go install -v github.com/projectdiscovery/alterx/cmd/alterx@latest && \
    go install -v github.com/ffuf/ffuf@latest && \
    go install -v github.com/tomnomnom/qsreplace@latest && \
    go install -v github.com/tomnomnom/unfurl@latest && \
    go install -v github.com/tomnomnom/assetfinder@latest && \
    go install -v github.com/tomnomnom/meg@latest && \
    go install -v github.com/tomnomnom/gron@latest && \
    go install -v github.com/hakluke/hakrawler@latest && \
    go install -v github.com/cgboal/sonern/cmd/soniern@latest 2>/dev/null || true && \
    go install -v github.com/dwisiswant0/crlfuzz/cmd/crlfuzz@latest && \
    go install -v github.com/Emoe/kxss@latest && \
    go install -v github.com/s0md3v/smap/cmd/smap@latest 2>/dev/null || true

# Update nuclei templates
RUN nuclei -update-templates

# ============================================
# PIPX PYTHON TOOLS
# ============================================
RUN pipx install arjun && \
    pipx install dirsearch && \
    pipx inject dirsearch setuptools && \
    pipx install wafw00f && \
    pipx install semgrep && \
    pipx install bandit && \
    pipx install safety && \
    pipx install checkov && \
    pipx install detect-secrets && \
    pipx install pip-audit && \
    pipx install pylint && \
    pipx install flake8 && \
    pipx install mypy && \
    pipx install black && \
    pipx install isort && \
    pipx install radon && \
    pipx install vulture && \
    pipx install pydocstyle && \
    pipx install gitleaks 2>/dev/null || true

# ============================================
# NPM GLOBAL TOOLS
# ============================================
ENV NPM_CONFIG_PREFIX=/home/pentester/.npm-global
RUN mkdir -p /home/pentester/.npm-global

RUN npm install -g retire@latest && \
    npm install -g eslint@latest && \
    npm install -g js-beautify@latest && \
    npm install -g jshint && \
    npm install -g snyk && \
    npm install -g npm-audit-html && \
    npm install -g @cyclonedx/cdxgen && \
    npm install -g eslint-plugin-security && \
    npm install -g depcheck && \
    npm install -g njsscan 2>/dev/null || true

# ============================================
# CUSTOM SECURITY TOOLS
# ============================================
WORKDIR /home/pentester/tools
RUN git clone https://github.com/aravind0x7/JS-Snooper.git && \
    chmod +x JS-Snooper/js_snooper.sh && \
    git clone https://github.com/xchopath/jsniper.sh.git && \
    chmod +x jsniper.sh/jsniper.sh && \
    git clone https://github.com/ticarpi/jwt_tool.git && \
    chmod +x jwt_tool/jwt_tool.py && \
    git clone https://github.com/danielmiessler/SecLists.git --depth 1 && \
    git clone https://github.com/swisskyrepo/PayloadsAllTheThings.git --depth 1 && \
    git clone https://github.com/fuzzdb-project/fuzzdb.git --depth 1 && \
    git clone https://github.com/devanshbatham/ParamSpider.git --depth 1 && \
    git clone https://github.com/s0md3v/Arjun.git --depth 1 && \
    git clone https://github.com/GerbenJavado/LinkFinder.git --depth 1 && \
    git clone https://github.com/m4ll0k/SecretFinder.git --depth 1 && \
    git clone https://github.com/mazen160/ggshield.git --depth 1 2>/dev/null || true

# ============================================
# ROOT TOOLS INSTALLATION
# ============================================
USER root

# TruffleHog - Secret Scanner
RUN curl -sSfL https://raw.githubusercontent.com/trufflesecurity/trufflehog/main/scripts/install.sh | sh -s -- -b /usr/local/bin

# ZAP Proxy
RUN apt-get update && apt-get install -y zaproxy

# Trivy - Container Security Scanner
RUN curl -sfL https://raw.githubusercontent.com/aquasecurity/trivy/main/contrib/install.sh | sh -s -- -b /usr/local/bin

# Wapiti - Web Application Scanner
RUN apt-get install -y wapiti

# Grype - Vulnerability Scanner
RUN curl -sSfL https://raw.githubusercontent.com/anchore/grype/main/install.sh | sh -s -- -b /usr/local/bin 2>/dev/null || true

# ============================================
# WHITE BOX MODE TOOLS
# ============================================
RUN apt-get update && apt-get install -y --no-install-recommends \
    cloc \
    cppcheck \
    shellcheck \
    tree \
    file \
    binutils \
    xxd \
    hexedit \
    socat \
    strace \
    ltrace \
    radare2 \
    yara \
    exiftool \
    libimage-exiftool-perl \
    patchelf \
    upx-ucl \
    binwalk \
    foremost \
    steghide \
    zsteg 2>/dev/null || true \
    && rm -rf /var/lib/apt/lists/*

# Install CodeQL for advanced code analysis
RUN mkdir -p /opt/codeql && \
    curl -L -o /tmp/codeql.tar.gz https://github.com/github/codeql-action/releases/latest/download/codeql-bundle-linux64.tar.gz 2>/dev/null || true && \
    if [ -f /tmp/codeql.tar.gz ]; then tar -xzf /tmp/codeql.tar.gz -C /opt/codeql --strip-components=1 && rm /tmp/codeql.tar.gz; fi

ENV PATH="/opt/codeql:${PATH}"

# ============================================
# ADDITIONAL NETWORK TOOLS FOR CONNECTIVITY
# ============================================
RUN apt-get update && apt-get install -y --no-install-recommends \
    openssh-client \
    sshpass \
    telnet \
    ftp \
    netcat-openbsd \
    traceroute \
    tcpdump \
    tshark \
    && rm -rf /var/lib/apt/lists/*

# ============================================
# CLEANUP
# ============================================
RUN apt-get autoremove -y && \
    apt-get autoclean && \
    rm -rf /var/lib/apt/lists/* /tmp/* /var/tmp/*

# ============================================
# ENVIRONMENT SETUP
# ============================================
ENV PATH="/home/pentester/go/bin:/home/pentester/.local/bin:/home/pentester/.npm-global/bin:/app/venv/bin:$PATH"
ENV VIRTUAL_ENV="/app/venv"
ENV POETRY_HOME="/opt/poetry"

WORKDIR /app

# ============================================
# CAIDO CLI
# ============================================
RUN ARCH=$(uname -m) && \
    if [ "$ARCH" = "x86_64" ]; then \
        CAIDO_ARCH="x86_64"; \
    elif [ "$ARCH" = "aarch64" ] || [ "$ARCH" = "arm64" ]; then \
        CAIDO_ARCH="aarch64"; \
    else \
        echo "Unsupported architecture: $ARCH" && exit 1; \
    fi && \
    wget -O caido-cli.tar.gz https://caido.download/releases/v0.48.0/caido-cli-v0.48.0-linux-${CAIDO_ARCH}.tar.gz && \
    tar -xzf caido-cli.tar.gz && \
    chmod +x caido-cli && \
    rm caido-cli.tar.gz && \
    mv caido-cli /usr/local/bin/

# ============================================
# SHALANCE ENVIRONMENT
# ============================================
ENV STRIX_SANDBOX_MODE=true
ENV SHALANCE_WHITE_BOX_ENABLED=true
ENV PYTHONPATH=/app
ENV REQUESTS_CA_BUNDLE=/etc/ssl/certs/ca-certificates.crt
ENV SSL_CERT_FILE=/etc/ssl/certs/ca-certificates.crt

RUN mkdir -p /workspace && chown -R pentester:pentester /workspace /app

COPY pyproject.toml poetry.lock ./

USER pentester
RUN poetry install --no-root --without dev --extras sandbox
RUN poetry run playwright install chromium

RUN /app/venv/bin/pip install -r /home/pentester/tools/jwt_tool/requirements.txt && \
    ln -s /home/pentester/tools/jwt_tool/jwt_tool.py /home/pentester/.local/bin/jwt_tool

# Install additional Python packages for white box analysis
RUN /app/venv/bin/pip install \
    requests \
    beautifulsoup4 \
    lxml \
    pyyaml \
    toml \
    jsonschema \
    cryptography \
    pyjwt \
    python-dateutil \
    aiohttp \
    httpx

RUN echo "# Shalance Sandbox Environment" > README.md

# ============================================
# COPY STRIX/SHALANCE CODE
# ============================================
COPY strix/__init__.py strix/
COPY strix/runtime/tool_server.py strix/runtime/__init__.py strix/runtime/runtime.py /app/strix/runtime/

COPY strix/tools/__init__.py strix/tools/registry.py strix/tools/executor.py strix/tools/argument_parser.py /app/strix/tools/

COPY strix/tools/browser/ /app/strix/tools/browser/
COPY strix/tools/file_edit/ /app/strix/tools/file_edit/
COPY strix/tools/notes/ /app/strix/tools/notes/
COPY strix/tools/python/ /app/strix/tools/python/
COPY strix/tools/terminal/ /app/strix/tools/terminal/
COPY strix/tools/proxy/ /app/strix/tools/proxy/
COPY strix/tools/root_terminal/ /app/strix/tools/root_terminal/
COPY strix/tools/collaboration/ /app/strix/tools/collaboration/
COPY strix/tools/cve_database/ /app/strix/tools/cve_database/
COPY strix/tools/strixdb/ /app/strix/tools/strixdb/

RUN echo 'export PATH="/home/pentester/go/bin:/home/pentester/.local/bin:/home/pentester/.npm-global/bin:$PATH"' >> /home/pentester/.bashrc && \
    echo 'export PATH="/home/pentester/go/bin:/home/pentester/.local/bin:/home/pentester/.npm-global/bin:$PATH"' >> /home/pentester/.profile

USER root
COPY containers/docker-entrypoint.sh /usr/local/bin/docker-entrypoint.sh
RUN chmod +x /usr/local/bin/docker-entrypoint.sh

USER pentester
WORKDIR /workspace

ENTRYPOINT ["docker-entrypoint.sh"]
