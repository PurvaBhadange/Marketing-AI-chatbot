import os
import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from backend.app.core.config import settings
from backend.app.api.endpoints import router as api_router
from backend.app.api.redirects import router as redirects_router
from backend.app.api.admin import admin_router
from backend.app.llm.ollama import ollama_client

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Model warm-up on startup: 1-token warmup prompt with keep_alive
    async def _warmup():
        try:
            await ollama_client.generate("hi", timeout=10.0)
        except Exception:
            pass
    asyncio.create_task(_warmup())
    yield

app = FastAPI(
    title="Marketing AI Chatbot API",
    description="Value-first Conversational Marketing Assistant for Smart Cookie & CJN",
    version="1.0.0",
    lifespan=lifespan
)

# Ensure static directories exist and mount static route
os.makedirs("static/cards", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API Router
app.include_router(api_router, prefix="/api")

# Include Tracked Redirects Router (/r/{cta_id})
app.include_router(redirects_router)

# Include Admin Router (/admin and /api/admin/metrics)
app.include_router(admin_router)

@app.get("/")
async def root():
    return {
        "name": "Marketing AI Chatbot API",
        "version": "1.0.0",
        "status": "online",
        "docs_url": "/docs"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.app.main:app", host=settings.APP_HOST, port=settings.APP_PORT, reload=True)
