import os
import httpx
from fastapi import APIRouter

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
        "type": "text",
        "text": {
            "body": "Hello from Kairo " } 

        # "template": {
        #     "name": "kairo_greeting",  
        #     "language": {
        #         "code": "en_US"
        #     }
        # }
        }

    async with httpx.AsyncClient() as client:
        response = await client.post(url, headers=headers, json=payload)

    return response.json()


router = APIRouter(prefix="/whatsapp")

@router.post("/start/{number}")
async def start_session(number: str):
    result = await send_template_message(number)
    return result