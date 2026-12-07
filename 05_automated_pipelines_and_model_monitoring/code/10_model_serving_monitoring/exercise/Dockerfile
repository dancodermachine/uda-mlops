FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Download the model while building, so it's stored inside the image
RUN python -c "from huggingface_hub import snapshot_download; snapshot_download('nateraw/vit-base-beans')"

COPY main.py .

EXPOSE 8000

CMD ["python", "-u", "main.py"]
