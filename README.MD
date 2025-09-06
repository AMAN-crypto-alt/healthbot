# HealthBot
 Multilingual health chatbot using Rasa + FastAPI + Twilio. Supports Google or 
AWS Translate.
 ## Features- WhatsApp & SMS interface via Twilio- Rasa NLU + stories (English + Hindi + Kannada + Marathi examples)
 14
- WHO + CoWIN public API lookups (read-only)- Google Cloud Translate / AWS Translate integration- Twilio signature verification and token validation- Outbreak polling & push subscriptions
 ## Quickstart
 1. Copy `.env.example` to `.env` and fill values.
 2. `pip install -r requirements.txt`
 3. Train Rasa: `cd rasa_project && rasa train`
 4. Start Rasa: `rasa run --enable-api --cors "*"`
 5. Start actions server (if using): `rasa run actions`
 6. Run backend: `uvicorn backend.main:app --reload --port 8000`
 7. Expose backend to public (ngrok) and configure Twilio webhook to `<ngrok
url>/twilio/webhook`
 ## Production notes- Use HTTPS and valid TLS certs.- Do not commit `.env` or secrets.- Use Twilio signature validation and optionally restrict inbound IPs.- Use IAM roles for AWS or Google service accounts for least-privilege.- Validate and clinically review all medical content