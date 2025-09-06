# rasa_project/actions/actions.py
import logging
import requests
from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher

# Import settings safely
try:
    from backend.config import settings
except ImportError:
    # fallback default if backend not available
    class _FallbackSettings:
        WHO_API_BASE = "https://www.who.int/api/news/diseaseoutbreaknews"

    settings = _FallbackSettings()

logger = logging.getLogger(__name__)


class ActionGetOutbreaks(Action):
    def name(self) -> str:
        return "action_get_outbreaks"

    def run(
        self,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: dict,
    ):
        try:
            r = requests.get(settings.WHO_API_BASE, timeout=10)
            r.raise_for_status()
            data = r.json()
            items = data.get("value", []) if isinstance(data, dict) else []

            if not items:
                text = "No outbreak data available right now."
            else:
                # Take top 3
                text = "\n".join(
                    [f"- {i.get('title', i.get('Headline', 'No title'))}" for i in items[:3]]
                )
        except Exception as e:
            logger.error(f"Failed to fetch outbreak data: {e}")
            text = "No outbreak data available right now."

        dispatcher.utter_message(text=text)
        return []
