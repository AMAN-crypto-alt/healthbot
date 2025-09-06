# backend/twilio_utils.py
import logging
from typing import Dict
from twilio.rest import Client
from twilio.request_validator import RequestValidator
from backend.config import settings

logger = logging.getLogger(__name__)

# Cached Twilio client
_twilio_client = None


def get_twilio_client() -> Client:
    """Return a singleton Twilio client instance."""
    global _twilio_client
    if _twilio_client is None:
        try:
            _twilio_client = Client(
                settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN
            )
            logger.info("Twilio client initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize Twilio client: {e}")
            raise
    return _twilio_client


def validate_twilio_request(url: str, params: Dict[str, str], signature: str) -> bool:
    """
    Validate incoming Twilio webhook request using X-Twilio-Signature header.

    Args:
        url: full absolute URL that Twilio requested (including query string if any)
        params: dict of request body or form parameters
        signature: value of 'X-Twilio-Signature' header

    Returns:
        True if request is valid, False otherwise.
    """
    if not settings.TWILIO_WEBHOOK_AUTH_FLAG:
        logger.warning("Skipping Twilio request validation (flag disabled)")
        return True

    validator = RequestValidator(settings.TWILIO_AUTH_TOKEN)
    is_valid = validator.validate(url, params, signature)

    if not is_valid:
        logger.warning("Invalid Twilio webhook signature detected")

    return is_valid


def send_twilio_message(to_number: str, body: str, channel: str = "whatsapp") -> str:
    """
    Send an outbound message using Twilio WhatsApp or SMS.

    Args:
        to_number: recipient phone number (e.g., '+91xxxxxx' or 'whatsapp:+91xxxxxx')
        body: text message content
        channel: 'whatsapp' or 'sms'

    Returns:
        Twilio message SID
    """
    client = get_twilio_client()

    from_num = (
        settings.TWILIO_WHATSAPP_FROM if channel == "whatsapp" else settings.TWILIO_SMS_FROM
    )

    try:
        message = client.messages.create(body=body, from_=from_num, to=to_number)
        logger.info(f"Message sent to {to_number} via {channel} (SID: {message.sid})")
        return message.sid
    except Exception as e:
        logger.error(f"Failed to send message to {to_number}: {e}")
        raise
