FROM python:3.11-slim

WORKDIR /app

COPY backend ./backend
COPY frontend ./frontend
COPY pipeline ./pipeline
COPY data/knowledge.sqlite.gz ./data/knowledge.sqlite.gz
RUN gunzip /app/data/knowledge.sqlite.gz

ENV PLANNING_HOST=0.0.0.0 \
    PLANNING_PORT=8766 \
    PLANNING_KNOWLEDGE_DB=/app/data/knowledge.sqlite \
    PUBLIC_READONLY=1 \
    PYTHONUNBUFFERED=1

EXPOSE 8766

CMD ["python", "backend/server.py"]
