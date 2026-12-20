from fastapi import FastAPI

from app.api.routes import health

app = FastAPI(title="Notely AI")

app.include_router(health.router)
