FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Download the model while building, so it's stored inside the image
RUN python -c "from huggingface_hub import snapshot_download; snapshot_download('elastic/distilbert-base-cased-finetuned-conll03-english')"

COPY main.py .

EXPOSE 8000

CMD ["python", "-u", "main.py"]