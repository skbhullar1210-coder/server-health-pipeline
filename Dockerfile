FROM python:3.11-slim
RUN apt-get update && apt-get install -y gcc && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN gcc -O2 src/c/analyze_metrics.c -o src/c/analyze_metrics
EXPOSE 8000
CMD ["sh", "-c", "python3 src/python/generate_data.py && python3 src/python/pipeline.py && uvicorn api.main:app --host 0.0.0.0 --port 8000"]
