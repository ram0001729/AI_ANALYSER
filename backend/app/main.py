from fastapi import FastAPI
from app.core.config import settings
from app.api import router as api_router
from app.api.websockets import router as ws_router
import app.db.base  # Ensure all models are imported and registered

from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix=settings.API_V1_STR)
app.include_router(ws_router)

@app.get("/")
def root():
    return {"message": "Welcome to AI Code Review Assistant API"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}
