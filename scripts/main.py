from fastapi import FastAPI
from app.whatsapp.router import router as whatsapp_router
from app.whatsapp.send_greeting import router as initiate_router
from app.whatsapp.razorpay_router import router as razorpay_router

app = FastAPI(
    title="Kairo AI",
    version="1.0.0"
)

app.include_router(whatsapp_router)

app.include_router(initiate_router)

app.include_router(razorpay_router)

@app.get("/")
def health_check():
    return {"status": "ok"}

