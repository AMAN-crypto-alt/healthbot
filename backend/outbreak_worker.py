# backend/outbreak_worker.py
import asyncio
import logging
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from backend.db import list_subscribers
from backend.twilio_utils import send_twilio_message
from backend.main import lookup_who_outbreaks

# Scheduler instance
scheduler = AsyncIOScheduler()

# Setup logger
logger = logging.getLogger(__name__)

async def poll_and_push():
    """Fetch outbreak news and push alerts to subscribers via Twilio."""
    try:
        outbreaks = await lookup_who_outbreaks()
        if not outbreaks:
            logger.info("No new outbreaks found")
            return

        # Take only top 3 headlines
        summary = []
        for o in outbreaks[:3]:
            title = o.get("title") or o.get("Headline") or "Outbreak"
            summary.append(f"{title[:120]}")

        msg = "⚠️ Health alert — recent outbreak updates:\n" + "\n".join(summary)

        # Send message to all subscribers
        subs = list_subscribers()
        logger.info(f"Sending outbreak alert to {len(subs)} subscribers")

        for phone, channel, language in subs:
            to = phone if channel == "sms" else f"whatsapp:{phone}"
            try:
                send_twilio_message(to, msg, channel=channel)
                logger.info(f"Sent outbreak alert to {phone} via {channel}")
            except Exception as e:
                logger.error(f"Failed to send outbreak alert to {phone}: {e}")

    except Exception as e:
        logger.error(f"Error in poll_and_push: {e}")


def start_scheduler():
    """Start APScheduler to poll every 6 hours."""
    scheduler.add_job(
        lambda: asyncio.create_task(poll_and_push()), 
        trigger="interval", 
        hours=6
    )
    scheduler.start()
    logger.info("Outbreak worker scheduler started (runs every 6 hours)")
