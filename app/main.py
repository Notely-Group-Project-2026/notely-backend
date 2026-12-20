from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import analysis, health
from app.core.config import get_settings
from app.ml.inference import NotePredictor

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Load the model once per process; a missing or incompatible checkpoint aborts startup.
    app.state.predictor = NotePredictor(settings.model_checkpoint_path)
    yield


app = FastAPI(
    title=settings.app_name,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

app.include_router(health.router)
app.include_router(analysis.router)
