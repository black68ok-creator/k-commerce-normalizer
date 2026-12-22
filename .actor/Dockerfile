# Convenience copy for Apify builds that look for .actor/Dockerfile (build context = repo root).
FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt "apify>=2"
COPY k_commerce_normalizer ./k_commerce_normalizer
COPY .actor ./.actor
CMD ["python", "-m", "k_commerce_normalizer.apify_main"]
