# import razorpay
# import os
# from dotenv import load_dotenv
# load_dotenv()
# import httpx
# from fastapi import APIRouter, HTTPException

# WHATSAPP_ACCESS_TOKEN = os.getenv("WHATSAPP_ACCESS_TOKEN")
# PHONE_NUMBER_ID = os.getenv("PHONE_NUMBER_ID")

# RAZORPAY_KEY_ID = os.getenv("RAZORPAY_KEY_ID")
# RAZORPAY_KEY_SECRET = os.getenv("RAZORPAY_KEY_SECRET")

# razorpay_client = razorpay.Client(
#     auth=(RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET)
# )


# async def create_payment_link(phone: str, amount_rupees: int):
#     try:
#         amount_paise = amount_rupees * 100

#         payment_link = razorpay_client.payment_link.create({
#             "amount": amount_paise,
#             "currency": "INR",
#             "description": "Test Payment from Kairo",
#             "customer": {
#                 "contact": phone,
#                 "email": "vishavgarg90@gmail.com"
#             },
#             "notify": {
#                 "sms": True,
#                 "email": True
#             }
#         })
#         print(payment_link["short_url"])
#         return payment_link["short_url"]

#     except Exception as e:
#         raise HTTPException(status_code=500, detail=str(e))
    

# async def send_payment_template(to_number: str, payment_link: str):
#     url = f"https://graph.facebook.com/v24.0/{PHONE_NUMBER_ID}/messages"

#     headers = {
#         "Authorization": f"Bearer {WHATSAPP_ACCESS_TOKEN}",
#         "Content-Type": "application/json",
#     }

#     payload = {
#         "messaging_product": "whatsapp",
#         "to": to_number,
#         "type": "template",
#         "template": {
#             "name": "kairo_payment",  
#             "language": {
#                 "code": "en_US"
#             },
#             "components": [
#                 {
#                     "type": "body",
#                     "parameters": [
#                         {
#                             "type": "text",
#                             "text": payment_link
#                         }
#                     ]
#                 }
#             ]
#         },
#     }

#     async with httpx.AsyncClient() as client:
#         response = await client.post(url, headers=headers, json=payload)

#     return response.json()



import razorpay
import os

RAZORPAY_KEY_ID = os.getenv("RAZORPAY_KEY_ID")
RAZORPAY_KEY_SECRET = os.getenv("RAZORPAY_KEY_SECRET")
RAZORPAY_PLAN_ID = os.getenv("RAZORPAY_PLAN_ID")

razorpay_client = razorpay.Client(
    auth=(RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET)
)


def create_subscription_for_user(phone_number: str):
    """
    Create subscription for a user using existing PLAN_ID.
    Attach phone number in notes for webhook identification.
    """

    subscription = razorpay_client.subscription.create({
        "plan_id": RAZORPAY_PLAN_ID,
        "total_count": 12,
        "customer_notify": 1,
        "notes": {
            "phone": phone_number
        }
    })

    return subscription