FROM pytorch/pytorch:latest

# Install system dependencies for building packages if necessary
RUN apt-get update && apt-get install -y git && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy requirements first to leverage Docker cache
COPY requirements.txt /app/requirements.txt

# Install python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Create non-root user (optional, but good practice if not needed)
# Since files are on NFS, permissions can be tricky, keeping it simple as root for now
# or we can pass UID/GID at runtime if permissions become an issue.

# Make sure HF_HOME points to our mounted cache
ENV HF_HOME=/app/.cache/huggingface

ENTRYPOINT ["python", "gen.py"]
