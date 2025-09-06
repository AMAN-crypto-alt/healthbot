# backend/translate_provider.py
import logging
from backend.config import settings

logger = logging.getLogger(__name__)

# Initialize translation provider
if settings.TRANSLATION_PROVIDER == "google":
    try:
        from google.cloud import translate_v2 as translate
        translate_client = translate.Client()

        def translate_text_to(text: str, target: str) -> str:
            """Translate text using Google Translate API."""
            if not text:
                return text
            result = translate_client.translate(text, target_language=target)
            return result.get("translatedText")

        logger.info("Google Translate provider initialized")

    except Exception as e:
        logger.error(f"Google Translate initialization failed: {e}")

        def translate_text_to(text: str, target: str) -> str:
            return text  # fallback no-op


elif settings.TRANSLATION_PROVIDER == "aws":
    try:
        import boto3

        aws_client = boto3.client(
            "translate",
            region_name=settings.AWS_REGION,
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
        )

        def translate_text_to(text: str, target: str) -> str:
            """Translate text using AWS Translate."""
            if not text:
                return text
            resp = aws_client.translate_text(
                Text=text, SourceLanguageCode="auto", TargetLanguageCode=target
            )
            return resp.get("TranslatedText")

        logger.info("AWS Translate provider initialized")

    except Exception as e:
        logger.error(f"AWS Translate initialization failed: {e}")

        def translate_text_to(text: str, target: str) -> str:
            return text  # fallback no-op


else:
    # No-op provider (default)
    def translate_text_to(text: str, target: str) -> str:
        """Return text unchanged (no translation provider configured)."""
        return text

    logger.warning("No translation provider selected — text will not be translated")
