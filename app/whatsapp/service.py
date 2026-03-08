# app/whatsapp/service.py
from datetime import datetime, timedelta
import os
from app.logs.logging import logger
import httpx
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.db.addUser import get_or_create_user
from app.db.repositories.working_memory_repo import get_working_memory
from app.db.repositories.semantic_memory_repo import get_semantic_memory
from app.db.repositories.session_history_repo import get_or_create_state
from core.handler import handle_user_message
from app.whatsapp.razorpay import create_subscription_for_user

FREE_LIMIT = 10


WHATSAPP_ACCESS_TOKEN = os.getenv("WHATSAPP_ACCESS_TOKEN")
PHONE_NUMBER_ID = os.getenv("PHONE_NUMBER_ID")
GRAPH_URL = f"https://graph.facebook.com/v24.0/{PHONE_NUMBER_ID}/messages"


def is_valid_whatsapp_message(body: dict) -> bool:
    return (
        body.get("object") == "whatsapp_business_account"
        and body.get("entry")
        and body["entry"][0].get("changes")
        and body["entry"][0]["changes"][0].get("value")
        and body["entry"][0]["changes"][0]["value"].get("messages")
    )


async def process_whatsapp_message(body: dict):
    """
    Entry point for WhatsApp webhook POST.
    """
    print("===== WEBHOOK POST RECEIVED =====")
    print("Full body:", body)

    try:
        value = body["entry"][0]["changes"][0]["value"]
        print("Extracted value:", value)

        if "messages" not in value:
            return

        message = value["messages"][0]
        wa_id = message["from"]   # <-- THIS IS PHONE NUMBER
        user_text = message["text"]["body"]

    except Exception as e:
        print("Error parsing webhook:", str(e))
        return

    print("Proceeding to DB logic...")
    
    try:
        db: Session = SessionLocal()
        print("DB session created")
        # ─────────────────────────────
        # 1 GET OR CREATE USER
        # ─────────────────────────────
        print("Creating or fetching user...")
        user = get_or_create_user(db, external_id=wa_id)
        print("User fetched:", user.id)

        user_id = user.id  # ← UUID
        # session_id = f"{user_id}_S1"  
        state = get_or_create_state(db, user_id)
        print("State loaded. Message count:", state.message_count)

        if not state.is_paid and state.total_messages >= FREE_LIMIT:

            if not state.paywall_sent:

                subscription = create_subscription_for_user(wa_id)

                payment_link = subscription["short_url"]

                await send_whatsapp_message(
                    wa_id=wa_id,
                    message=(
                        "I’m enjoying this conversation. Unfortunately my cloud bill is enjoying it too.\n\n"
                        "Unlock premium you get me for a whole month. No limits, just deep talks.\n"
                        f"{payment_link}"
                    ),
                )
                # I’d love to keep this deep dive going, but my server bills are as real as my perspective.
                state.paywall_sent = True
                db.commit()

            return

        now = datetime.utcnow()
        if (
            state.last_message_time
            and now - state.last_message_time > timedelta(hours=6)
        ):
            state.session_number += 1
            state.message_count = 0
            state.last_intensity = 0.0

        session_id = f"{user_id}_S{state.session_number}"

        # ─────────────────────────────
        # 2 LOAD MEMORY
        # ─────────────────────────────
        working_memory = get_working_memory(
            db,
            user_id=user_id,
        )

        semantic_memory = get_semantic_memory(
            db,
            user_id=user_id,
        )

        # ─────────────────────────────
        # 3 CALL CORE HANDLER
        # ─────────────────────────────
        print("Calling handle_user_message...")
        result = handle_user_message(
            db=db,
            user_id=user_id,  
            session_id=session_id,
            user_message=user_text,
            working_memory=working_memory,
            semantic_memory=semantic_memory,
            message_count=state.message_count,
            last_intensity=state.last_intensity,
        )

        response_text = result["response"]
        print("response_text content:", response_text)
        await send_whatsapp_message(
            wa_id=wa_id,
            message=response_text
        )

        # UPDATE STATE
        state.last_intensity = result["last_intensity"]
        state.message_count = result["message_count"]
        state.last_message_time = now
        state.total_messages += 1
        state.updated_at = now

        db.commit()

        

    finally:
        db.close()


async def send_whatsapp_message(
    wa_id: str,
    message: str,
) -> None:
    """
    Sends a WhatsApp text message using Meta Graph API.
    Non-blocking. Production safe.
    """
    print("Sending WhatsApp reply to:", wa_id)
    print("Message content:", message)

    if not WHATSAPP_ACCESS_TOKEN or not PHONE_NUMBER_ID:
        logger.error("WhatsApp credentials missing in environment variables.")
        return

    payload = {
        "messaging_product": "whatsapp",
        "to": wa_id,
        "type": "text",
        "text": {
            "body": message
        },
    }

    headers = {
        "Authorization": f"Bearer {WHATSAPP_ACCESS_TOKEN}",
        "Content-Type": "application/json",
    }

    try:
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.post(
                GRAPH_URL,
                headers=headers,
                json=payload
            )
        print("WhatsApp API status:", response.status_code)
        print("WhatsApp API response:", response.text)

        if response.status_code != 200:
            logger.error(
                f"WhatsApp send failed | status={response.status_code} | body={response.text}"
            )
        else:
            logger.info("WhatsApp message sent successfully.")

    except httpx.RequestError as e:
        logger.exception(f"Webhook processing error: {e}")