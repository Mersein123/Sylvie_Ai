FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

COPY Backend/requirements.txt ./requirements.txt

RUN apt-get update \
    && apt-get upgrade -y --no-install-recommends \
    && apt-get install -y --no-install-recommends \
        dnsutils \
        gcc \
        iputils-ping \
        libc6-dev \
        libgomp1 \
        nmap \
        traceroute \
    && python -m pip install --no-cache-dir \
        pip==26.3 \
        setuptools==84.2.1 \
        wheel==0.48.0 \
        jaraco-context==6.1.2 \
    && pip install --no-cache-dir -r requirements.txt \
    && python -m pip uninstall --yes setuptools wheel \
    && apt-get purge -y --auto-remove gcc libc6-dev \
    && rm -rf /var/lib/apt/lists/*

COPY Backend/app ./app
COPY Backend/init_network_config.py ./init_network_config.py
RUN mkdir -p /app/data/chroma /app/logs \
    && useradd --create-home --uid 10001 appuser \
    && chown -R appuser:appuser /app

USER appuser

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1"]
