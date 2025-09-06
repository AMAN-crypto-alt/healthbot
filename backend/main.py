# backend/main.py
import logging
from fastapi import FastAPI, Request, Header, HTTPException
from fastapi.responses import PlainTextResponse
from starlette.middleware.cors import CORSMiddleware
import httpx
from slowapi import Limiter
from slowapi.util import get_remote_address

from backend.config import settings
from backend.db import init_db, add_subscriber
from backend.twilio_utils import validate_twilio_request, send_twilio_message
from backend.translate_provider import translate_text_to

# -----------------------------------------------------------
# Logging setup
# -----------------------------------------------------------
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

# -----------------------------------------------------------
# FastAPI app setup
# -----------------------------------------------------------
limiter = Limiter(key_func=get_remote_address)
app = FastAPI()
app.state.limiter = limiter

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize DB
init_db()


# -----------------------------------------------------------
# Twilio Webhook
# -----------------------------------------------------------
@app.post("/twilio/webhook")
async def twilio_webhook(request: Request, x_twilio_signature: str = Header(None)):
    logger.info("Webhook received")

    # Security: validate IP restriction if configured
    if settings.ALLOWED_INBOUND_IPS:
        client_ip = request.client.host
        allowed = [ip.strip() for ip in settings.ALLOWED_INBOUND_IPS.split(",") if ip.strip()]
        logger.info(f"Incoming IP: {client_ip}, Allowed: {allowed}")
        if allowed and client_ip not in allowed:
            logger.warning("Forbidden IP")
            raise HTTPException(status_code=403, detail="Forbidden")

    # Validate Twilio signature
    form = await request.form()
    url = str(request.url)
    params = {k: v for k, v in form.items()}
    signature = x_twilio_signature

    if settings.TWILIO_WEBHOOK_AUTH_FLAG:
        if not signature:
            logger.error("Missing Twilio signature")
            raise HTTPException(status_code=400, detail="Missing Twilio signature")
        if not validate_twilio_request(url, params, signature):
            logger.error("Invalid Twilio signature")
            raise HTTPException(status_code=403, detail="Invalid Twilio signature")

    from_number = form.get("From")
    body = form.get("Body")
    logger.info(f"From: {from_number}, Body: {body}")

    # Normalize channel
    if from_number and from_number.startswith("whatsapp:"):
        channel = "whatsapp"
        phone = from_number.split(":", 1)[1]
    else:
        channel = "sms"
        phone = from_number

    # Subscription flow
    if body and body.strip().lower() in ("subscribe", "start"):
        add_subscriber(phone, channel=channel)
        reply_text = (
            "You are subscribed to local health alerts. "
            "Send 'outbreaks', 'vaccine <pincode>' or 'symptoms <disease>'. "
            "This bot is for informational purposes only."
        )
        send_twilio_message(from_number, reply_text, channel=channel)
        return PlainTextResponse("OK")

    # Forward to Rasa
    try:
        async with httpx.AsyncClient() as client:
            r = await client.post(
                settings.RASA_URL,
                json={"sender": phone, "message": body},
                timeout=20.0,
            )
            r.raise_for_status()
            rasa_msgs = r.json()
    except Exception as e:
        logger.error(f"Error contacting Rasa: {e}")
        raise HTTPException(status_code=500, detail="Rasa unavailable")

    final_texts = []
    for m in rasa_msgs:
        text = m.get("text", "")
        # Handle outbreak placeholders
        if "{{OUTBREAKS}}" in text:
            outbreaks = await lookup_who_outbreaks()
            if outbreaks:
                lines = []
                for o in outbreaks[:3]:
                    title = o.get("title") or o.get("Headline") or "Outbreak"
                    summary = o.get("summary") if isinstance(o, dict) else ""
                    lines.append(f"- {title}: {summary[:200]}")
                text = text.replace("{{OUTBREAKS}}", "\n".join(lines))
            else:
                text = text.replace("{{OUTBREAKS}}", "No outbreak alerts found.")
        final_texts.append(text)

    if final_texts:
        send_twilio_message(from_number, final_texts[0], channel=channel)

    return PlainTextResponse("OK")


# -----------------------------------------------------------
# WHO Outbreak Lookup
# -----------------------------------------------------------
async def lookup_who_outbreaks():
    async with httpx.AsyncClient() as client:
        try:
            r = await client.get(settings.WHO_API_BASE, timeout=20.0)
            r.raise_for_status()
            data = r.json()
            items = data.get("value", []) if isinstance(data, dict) else []
            return items
        except Exception as e:
            logger.error(f"Error fetching WHO outbreaks: {e}")
            return []


# -----------------------------------------------------------
# Startup Hook
# -----------------------------------------------------------
@app.on_event("startup")
async def startup_event():
    try:
        from backend.outbreak_worker import start_scheduler
        start_scheduler()
        logger.info("Scheduler started successfully")
    except Exception as e:
        logger.warning(f"Scheduler not started: {e}")
