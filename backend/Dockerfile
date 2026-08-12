FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    libgl1 \
    libglib2.0-0 \
    curl \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Create models directory
RUN mkdir -p /app/models

ENV MODEL_CHECKPOINT_PATH=/app/models/best_model.pth
ENV PORT=8000

EXPOSE 8000

# Download model from S3 before starting server (if MODEL_URL env var is set)
CMD bash -c 'if [ -n "$MODEL_URL" ]; then echo "Downloading model from S3..."; curl -L -o /app/models/best_model.pth "$MODEL_URL"; fi && uvicorn app.main:app --host 0.0.0.0 --port 8000'
