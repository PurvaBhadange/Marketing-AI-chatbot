FROM node:22-bookworm-slim AS web
WORKDIR /web
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ ./
CMD ["npm","run","dev","--","--host","0.0.0.0","--port","5173","--strictPort"]

FROM python:3.12-slim AS api
WORKDIR /app
ENV PIP_NO_CACHE_DIR=1 OMP_NUM_THREADS=2
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 && rm -rf /var/lib/apt/lists/*
COPY requirements.txt .
RUN pip install --index-url https://download.pytorch.org/whl/cpu torch && pip install -r requirements.txt
RUN python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')"
COPY backend/ backend/
COPY frontend/src/manual.json frontend/src/tv.json frontend/src/assistance.json frontend/src/
COPY marketing/ marketing/
COPY knowledge/cjn/ knowledge/cjn/
RUN python -m backend.app.rag.ingest_cjn --rebuild
CMD ["sh","-ec","export DB_PASSWORD=$(cat /keys/password); export APP_SECRET_KEY=$(python -c 'import secrets;print(secrets.token_hex(32))'); python -m alembic -c backend/alembic.ini upgrade head; exec python -m uvicorn backend.app.main:app --host 0.0.0.0 --port 8000"]
