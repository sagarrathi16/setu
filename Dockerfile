FROM node:22-alpine AS ui-builder
WORKDIR /ui
COPY frontend/package*.json ./
RUN npm install --no-audit --no-fund
COPY frontend/ ./
RUN npm run build

FROM python:3.12-slim
WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    BHAAVBOL_DB_PATH=/app/data/bhaavbol.db \
    BHAAVBOL_STATIC_DIR=/app/frontend/dist

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY backend/ ./backend/
COPY --from=ui-builder /ui/dist ./frontend/dist/

RUN mkdir -p /app/data

EXPOSE 3000

CMD ["uvicorn", "backend.app:app", "--host", "0.0.0.0", "--port", "3000"]
