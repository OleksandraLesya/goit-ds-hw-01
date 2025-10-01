# Use official Python image (slimmer than Ubuntu)
FROM python:3.12-slim

# Metadata
LABEL authors="VivoBook"

# Set working directory inside container
WORKDIR /app

# Install system dependencies
RUN apt-get update \
    && apt-get install -y --no-install-recommends curl build-essential \
    && rm -rf /var/lib/apt/lists/*

# Install Poetry
RUN curl -sSL https://install.python-poetry.org | python3 -

# Add Poetry to PATH
ENV PATH="/root/.local/bin:$PATH"

# Copy pyproject.toml and poetry.lock first (for caching)
COPY pyproject.toml poetry.lock* ./

# Disable package mode (we just want dependencies, no packaging)
RUN poetry install --no-interaction --no-ansi --no-root

# Copy all project files
COPY . .

# Default command: run your bot
ENTRYPOINT ["python", "cli_assistant_bot.py"]
