FROM python:3.12-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    build-essential \
    cmake \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/*

# Install locally downloaded CPU-only PyTorch
COPY docker-wheels/ /tmp/docker-wheels/

RUN pip install --no-cache-dir /tmp/docker-wheels/*.whl \
    && rm -rf /tmp/docker-wheels

# Install the remaining project dependencies
COPY requirements.txt .

RUN pip install --no-cache-dir \
    --default-timeout=300 \
    --retries=10 \
    -r requirements.txt

COPY . .

ENV PYTHONPATH=/app

EXPOSE 8000

CMD ["uvicorn", "app.api.main:app", "--host", "0.0.0.0", "--port", "8000"]