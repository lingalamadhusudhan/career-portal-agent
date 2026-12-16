FROM python:3.12-slim

ENV TZ=Asia/Kolkata \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# Install system libraries needed by Chromium / Playwright
RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates \
    libnss3 \
    libnspr4 \
    libatk1.0-0 \
    libatk-bridge2.0-0 \
    libcups2 \
    libdrm2 \
    libxkbcommon0 \
    libxcomposite1 \
    libxdamage1 \
    libxfixes3 \
    libxrandr2 \
    libgbm1 \
    libasound2 \
    && rm -rf /var/lib/apt/lists/*

COPY agent/requirements.txt ./agent/requirements.txt
RUN python -m pip install --upgrade pip \
    && pip install -r agent/requirements.txt \
    && python -m playwright install chromium

COPY agent/ ./agent/
COPY docs/ ./docs/

RUN mkdir -p docs/reports && chmod -R 777 /app/docs

CMD ["sh", "-c", "python agent/test_agent.py && python agent/validate_report.py"]