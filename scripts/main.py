from fastapi import FastAPI
from app.whatsapp.router import router as whatsapp_router
from app.whatsapp.send_greeting import router as initiate_router
from app.db.session import engine
from app.db.models import Base
from contextlib import asynccontextmanager

app = FastAPI(
    title="Kairo AI",
    version="1.0.0"
)

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield

app.include_router(whatsapp_router)

app.include_router(initiate_router)

@app.get("/")
def health_check():
    return {"status": "ok"}

