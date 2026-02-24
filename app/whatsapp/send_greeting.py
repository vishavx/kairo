import os
import httpx
from fastapi import APIRouter, HTTPException

WHATSAPP_ACCESS_TOKEN = os.getenv("WHATSAPP_ACCESS_TOKEN")
PHONE_NUMBER_ID = os.getenv("PHONE_NUMBER_ID")


async def send_template_message(to_number: str):
    url = f"https://graph.facebook.com/v24.0/{PHONE_NUMBER_ID}/messages"

    headers = {
        "Authorization": f"Bearer {WHATSAPP_ACCESS_TOKEN}",
        "Content-Type": "application/json",
    }

    payload = {
        "messaging_product": "whatsapp",
        "to": to_number,
        "type": "template",
        # "text": {
        #     "body": "Hello from Kairo " } 
        "template": {
            "name": "kairo_greeting",  
            "language": {
                "code": "en_US"
            },
        },
        }

    async with httpx.AsyncClient() as client:
        response = await client.post(url, headers=headers, json=payload)

    return response.json()


router = APIRouter(prefix="/whatsapp")

@router.post("/start/{number}")
async def start_session(number: str):
    try:
        normalized_number = normalize_indian_number(number)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid phone number")

    whatsapp_response = await send_template_message(normalized_number)

    return {
        "status": "template_sent",
        "phone_number": normalized_number,
        "meta_response": whatsapp_response,
    }


def normalize_indian_number(number: str) -> str:
    number = number.strip().replace("+", "")

    if len(number) == 10:
        return "91" + number

    if len(number) == 12 and number.startswith("91"):
        return number

    raise ValueError("Invalid phone number format")


# curl -X POST https://web-production-035d6.up.railway.app/whatsapp/start/8360063474

# python manual_trigger.py
# import asyncio
# from app.whatsapp.router import send_template_message, normalize_indian_number

# async def main():
#     number = normalize_indian_number("8360063474")
#     result = await send_template_message(number)
#     print(result)

# asyncio.run(main())