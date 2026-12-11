FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    FRAUD_MODEL_PATH=/app/artifacts/fraud_model.joblib \
    AIDO_UPLOADS_DIR=/app/uploads

WORKDIR /app
COPY service-requirements.txt ./service-requirements.txt
RUN pip install --no-cache-dir -r service-requirements.txt
COPY service ./service
COPY src ./src
RUN useradd --create-home --uid 10001 appuser && mkdir -p /app/uploads /app/artifacts && chown -R appuser:appuser /app

USER appuser
EXPOSE 8001
CMD ["uvicorn", "service.app:app", "--host", "0.0.0.0", "--port", "8001"]
