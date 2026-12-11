FROM node:22-bookworm-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN apt-get update \
    && apt-get install -y --no-install-recommends python3 python3-venv \
    && rm -rf /var/lib/apt/lists/* \
    && python3 -m venv /opt/aido-ml

WORKDIR /app
COPY server/package*.json ./server/
RUN cd server && npm ci --omit=dev

COPY ml/requirements.txt ./ml/requirements.txt
RUN /opt/aido-ml/bin/pip install --no-cache-dir -r ml/requirements.txt

COPY server ./server
COPY ml/anomaly_scan.py ./ml/anomaly_scan.py
RUN mkdir -p /app/server/uploads && chown -R node:node /app/server/uploads

ENV NODE_ENV=production \
    PORT=5000 \
    ML_PYTHON=/opt/aido-ml/bin/python
EXPOSE 5000
USER node
CMD ["node", "server/server.js"]
