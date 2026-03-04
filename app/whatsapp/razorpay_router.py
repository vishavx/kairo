from fastapi import APIRouter, Request, HTTPException
import hmac
import hashlib
from typing import Dict, Any
import os
import json
from app.db.session import SessionLocal
from app.db.models import User, ConversationState

router = APIRouter(prefix="/razorpay")

RAZORPAY_WEBHOOK_SECRET = os.getenv("RAZORPAY_WEBHOOK_SECRET")


@router.post("/webhook")
async def razorpay_webhook(request: Request):

    body = await request.body()
    signature = request.headers.get("X-Razorpay-Signature")

    generated_signature = hmac.new(
        RAZORPAY_WEBHOOK_SECRET.encode(),
        body,
        hashlib.sha256
    ).hexdigest()

    if not hmac.compare_digest(generated_signature, signature):
        raise HTTPException(status_code=400, detail="Invalid signature")

    data = json.loads(body)
    event = data.get("event")

    if event == "subscription.activated":

        # subscription = data["payload"]["subscription"]["entity"]
        # phone = subscription["notes"].get("phone")

        data: Dict[str, Any] = json.loads(body)

        subscription: Dict[str, Any] = data["payload"]["subscription"]["entity"]

        notes: Dict[str, Any] = subscription.get("notes", {})

        phone: str | None = notes.get("phone")


        if phone:
            db = SessionLocal()

            user = db.query(User).filter(User.external_id == phone).first()

            if user:
                state = db.query(ConversationState).filter_by(
                    user_id=user.id
                ).first()

                if state:
                    state.is_paid = True
                    state.paywall_sent = False
                    db.commit()

            db.close()

    return {"status": "ok"}