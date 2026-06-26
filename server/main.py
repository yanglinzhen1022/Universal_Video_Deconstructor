from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from server.app.core.config import settings
from server.app.api.endpoints import router as api_router
from server.app.api.trends import router as trends_router
from server.app.db.base import engine, Base

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Ensure directories exist on startup
    settings.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    settings.FRAME_DIR.mkdir(parents=True, exist_ok=True)
    
    # Create database tables
    Base.metadata.create_all(bind=engine)
    
    import httpx
    app.state.http_client = httpx.AsyncClient(
        follow_redirects=True,
        timeout=httpx.Timeout(10.0, read=None)
    )
    
    yield
    
    await app.state.http_client.aclose()

app = FastAPI(title="Universal Video Deconstructor API", lifespan=lifespan)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For development, allow all. In production, specify frontend URL.
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)
app.include_router(trends_router)

@app.get("/health")
def health_check():
    return {"status": "ok"}
