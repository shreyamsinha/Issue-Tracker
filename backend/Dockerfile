# ── Stage 1: builder ─────────────────────────────────────────────────────────
# Installs dependencies into an isolated venv using uv (no dev deps).
FROM python:3.13-slim AS builder

WORKDIR /app

# Grab the uv binary from the official image — faster than pip install uv.
COPY --from=ghcr.io/astral-sh/uv:0.11.7 /uv /uvx /bin/

# Copy dependency manifests first — Docker caches this layer until
# pyproject.toml or uv.lock changes, so re-builds only re-install when deps change.
COPY pyproject.toml uv.lock .python-version ./

# Install production dependencies only (cached until manifests change).
RUN uv sync --frozen --no-dev --no-install-project

# Copy source, then install the project itself into the venv.
COPY app/ ./app/
RUN uv sync --frozen --no-dev

# Copy Alembic migration machinery into builder for consistent sourcing.
COPY alembic/ ./alembic/
COPY alembic.ini ./

# ── Stage 2: runtime ────────────────────────────────────────────────────────
# Clean image — only the venv + application code, no build tools.
FROM python:3.13-slim AS runtime

WORKDIR /app

# PYTHONDONTWRITEBYTECODE=1  → no .pyc files (smaller image, no stale caches)
# PYTHONUNBUFFERED=1         → stdout/stderr appear instantly in `docker logs`
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/app/.venv/bin:$PATH"

# Copy only the venv (with project installed) from builder.
COPY --from=builder /app/.venv /app/.venv

# Copy application code + Alembic migration machinery — all from builder.
COPY --from=builder /app/app ./app/
COPY --from=builder /app/alembic ./alembic/
COPY --from=builder /app/alembic.ini ./

# Copy entrypoint script that runs migrations then starts the server.
# sed strips Windows-style \r\n line endings so the shebang is valid on Linux.
COPY entrypoint.sh ./
RUN sed -i 's/\r$//' entrypoint.sh && chmod +x entrypoint.sh

# Never run as root — limits blast radius if the container is compromised.
RUN useradd --create-home appuser
USER appuser

EXPOSE 8000

ENTRYPOINT ["./entrypoint.sh"]
