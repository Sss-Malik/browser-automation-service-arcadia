import httpx
import hmac
import hashlib
import json
from app.core.config import settings
import time

async def send_webhook(payload: dict):
    try:
        payload["timestamp"] = int(time.time())
        payload = json.dumps(payload)

        signature = hmac.new(
            settings.laravel_webhook_secret.encode(),
            payload.encode(),
            hashlib.sha256
        ).hexdigest()

        headers = {
            "Content-Type": "application/json",
            "X-Webhook-Signature": signature
        }

        async with httpx.AsyncClient() as client:
            await client.post(settings.laravel_webhook_url, content=payload, headers=headers)

    except Exception as e:
        print(f"Webhook failed: {e}")