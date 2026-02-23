from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import PlainTextResponse
from app.whatsapp.service import process_whatsapp_message
import os
from dotenv import load_dotenv
load_dotenv()
import logging

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/webhook")

WHATSAPP_VERIFY_TOKEN = os.getenv("WHATSAPP_VERIFY_TOKEN")


@router.get("")
async def verify_webhook(request: Request):
    params = request.query_params
    mode = params.get("hub.mode")
    token = params.get("hub.verify_token")
    challenge = params.get("hub.challenge")

    if mode == "subscribe" and token == WHATSAPP_VERIFY_TOKEN:
        return PlainTextResponse(content=challenge, status_code=200)
    
    raise HTTPException(status_code=403, detail="Verification failed")



@router.post("")
async def receive_message(request: Request):
    """
    WhatsApp webhook receiver.
    Always returns 200 to prevent Meta retry storms.
    """
    try:
        body = await request.json()
        await process_whatsapp_message(body)

    except Exception as e:
        logger.exception("Webhook processing error",repr(e))

    # Always return 200 OK
    return {"status": "ok"}

@router.get("/init-db")
def init_db():
    from app.db.models import Base
    from app.db.session import engine
    import app.db.models  # ensure models registered

    Base.metadata.create_all(bind=engine)
    return {"status": "tables created"}