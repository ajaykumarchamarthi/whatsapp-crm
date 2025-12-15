from fastapi import APIRouter,Request, Query, HTTPException
from database import db_depedency
from dotenv import load_dotenv
import os
import requests
from helpers.lead_messages import get_or_create_lead, save_message, handle_incoming, handle_status

load_dotenv()

VERIFY_TOKEN = os.getenv("VERIFY_TOKEN")
WHATSAPP_TOKEN = os.getenv("WHATSAPP_TOKEN")

router = APIRouter(prefix="/whatsapp", tags=["whatsapp"])

@router.get("/webhook")
async def verify_webhook(hub_mode: str = Query(None, alias="hub.mode"), hub_challenge: str = Query(None, alias="hub.challenge"), hub_verify_token: str = Query(None, alias="hub.verify_token")):
    print("Verify Initiated", hub_mode, hub_verify_token)
    print("Comapare", VERIFY_TOKEN, hub_verify_token)
    if hub_mode == "subscribe" and hub_verify_token == VERIFY_TOKEN:
        print("Verified Sucessfully")
        return int(hub_challenge)
    raise HTTPException(status_code=403, detail="Forbidden")

@router.post("/webhook")
async def webhook(request: Request, db: db_depedency):
    data = await request.json()

    print(data)

    for entry in data.get("entry", []):
        for change in entry.get("changes", []):
            value = change.get("value", {})

            # Incoming messages (customer - you)
            if "messages" in value:
                contacts = value.get("contacts", [])
                handle_incoming(value["messages"], contacts, db)

            # Status updates [read/delivered/sent]
            if "statuses" in value:
                handle_status(value["statuses"], db)

    print("Webhook triggered")
    return { "status": "ok" }

@router.post("/send")
async def send_message(to: str, message: str, db: db_depedency):
    url = f"https://graph.facebook.com/v24.0/{os.getenv('PHONE_NUMBER_ID')}/messages"

    payload = {
        "messaging_product": 'whatsapp',
        "to": to,
        "type": "text",
        "text": {"body": message}
    }

    headers = {
        "Authorization": f"Bearer {WHATSAPP_TOKEN}",
        "Content-Type": "application/json"
    }

    res = requests.post(url, json=payload, headers=headers).json()
    print("Send Response:", res)

    wa_msg_id = res.get("messages", [{}])[0].get("id")

    # Save outbound message
    lead = await get_or_create_lead(db, to)
    await save_message(db, lead_id=lead.id, direction = "outbound", msg_type = "text", content = message, wa_msg_id = wa_msg_id, status = "sent")

    return res
