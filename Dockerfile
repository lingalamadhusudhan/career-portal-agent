# ==========================================
# Stage 1: Python Dependency Builder
# ==========================================

FROM python:3.12-slim-bookworm AS builder

WORKDIR /build

ENV PIP_DISABLE_PIP_VERSION_CHECK=1

RUN python -m venv /opt/venv

ENV PATH="/opt/venv/bin:${PATH}"

COPY agent/requirements.txt .

RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir \
       -r requirements.txt


# ==========================================
# Stage 2: Application Runtime
# ==========================================

FROM python:3.12-slim-bookworm AS runtime

WORKDIR /app

ENV PATH="/opt/venv/bin:${PATH}" \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PLAYWRIGHT_BROWSERS_PATH=/opt/browsers \
    TZ=Asia/Kolkata

COPY --from=builder /opt/venv /opt/venv

# Install Chromium and required Linux libraries
RUN mkdir -p /opt/browsers \
    && apt-get update \
    && apt-get install -y --no-install-recommends \
       libatomic1 \
       tzdata \
    && python -m playwright install --with-deps chromium \
    && rm -rf /var/lib/apt/lists/*

# Create non-root application user
RUN groupadd --gid 10001 appgroup \
    && useradd \
       --uid 10001 \
       --gid appgroup \
       --create-home \
       appuser

# Copy application files
COPY --chown=appuser:appgroup agent/ /app/agent/
COPY --chown=appuser:appgroup docs/ /app/docs/
COPY --chown=appuser:appgroup docker/entrypoint.sh /app/entrypoint.sh

RUN mkdir -p /app/docs/reports \
    && chown -R appuser:appgroup /app \
    && chmod -R a+rX /opt/browsers \
    && chmod +x /app/entrypoint.sh

USER appuser


# ==========================================
# Stage 3: Career Portal Testing Agent
# ==========================================

FROM runtime AS testing

ENV PORTAL_URL="https://www.cloudflare.com/careers/" \
    JOB_BOARD_URL="https://boards-api.greenhouse.io/v1/boards/cloudflare/jobs"

ENTRYPOINT ["/app/entrypoint.sh"]

CMD ["python", "agent/test_agent.py"]


# ==========================================
# Stage 4: Lightweight Dashboard Server
# ==========================================

FROM python:3.12-slim-bookworm AS dashboard

WORKDIR /app

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

RUN groupadd --gid 10001 appgroup \
    && useradd \
       --uid 10001 \
       --gid appgroup \
       --create-home \
       appuser

COPY --chown=appuser:appgroup docs/ /app/docs/

USER appuser

EXPOSE 8000

HEALTHCHECK --interval=30s \
    --timeout=5s \
    --start-period=10s \
    --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/schedule_report.json', timeout=3)" || exit 1

CMD ["python", "-m", "http.server", "8000", "--bind", "0.0.0.0", "--directory", "/app/docs"]