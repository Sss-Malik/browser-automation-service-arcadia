import hmac
import hashlib
import time

from fastapi import Request, HTTPException

from app.core.config import settings


async def verify_request_signature(request: Request):
    """FastAPI dependency to verify HMAC signature from Laravel."""
    signature = request.headers.get("X-Request-Signature")
    timestamp = request.headers.get("X-Request-Timestamp")

    if not signature or not timestamp:
        raise HTTPException(status_code=403, detail="Missing signature headers")

    # Reject requests older than 30 seconds
    try:
        ts = int(timestamp)
    except (ValueError, TypeError):
        raise HTTPException(status_code=403, detail="Invalid timestamp")

    if abs(time.time() - ts) > 30:
        raise HTTPException(status_code=403, detail="Request expired")

    body = await request.body()
    expected = hmac.new(
        settings.automation_api_secret.encode(),
        f"{timestamp}.".encode() + body,
        hashlib.sha256,
    ).hexdigest()

    if not hmac.compare_digest(expected, signature):
        raise HTTPException(status_code=403, detail="Invalid signature")