FROM python:3.12-slim
WORKDIR /app

# Install system dependencies needed by Reflex/Bun setup and diagnostics.
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    curl \
    unzip \
    iproute2 \
    && rm -rf /var/lib/apt/lists/*

ENV PYTHONUNBUFFERED=1 \
    REFLEX_ENV=prod

COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt

COPY . .

RUN python -m reflex init
RUN python -m reflex export --frontend-only --no-zip --env prod

EXPOSE 3000

CMD ["python", "deploy/serve_reflex_prod.py"]
