# Container image for the NER (named entity recognition) API.
# Build: docker build -t ner-api .
# Run:   docker run -p 8000:8000 ner-api

# Base image: a minimal Debian with Python 3.12 preinstalled
# ("slim" leaves out extra system packages to keep the image small)
FROM python:3.12-slim

# All following commands run in /app inside the container (created if missing)
WORKDIR /app

# Copy only requirements.txt first and install the packages.
# Docker caches each step: as long as requirements.txt doesn't change, this
# slow install step is reused on rebuilds, even when main.py changes.
COPY requirements.txt .
# --no-cache-dir: don't keep pip's download cache, so the image stays smaller
RUN pip install --no-cache-dir -r requirements.txt

# Copy the application code (after the install, so code changes rebuild fast)
COPY main.py .

# Document that the app listens on port 8000
# (informational only; the port is actually published with "docker run -p")
EXPOSE 8000

# Command run when the container starts: serve the FastAPI app in main.py with
# uvicorn. --host 0.0.0.0 accepts connections from outside the container
# (127.0.0.1 would only accept them from inside it).
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
