# LLM-generated code
FROM ghcr.io/astral-sh/uv:python3.13-bookworm-slim
WORKDIR /app

# Installera paketen
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen

COPY . .