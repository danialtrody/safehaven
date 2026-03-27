import logging
import os
from functools import lru_cache

import httpx

logger = logging.getLogger(__name__)


class NotificationService:
    def __init__(self) -> None:
        self.account_sid = os.getenv("TWILIO_ACCOUNT_SID", "")
        self.auth_token = os.getenv("TWILIO_AUTH_TOKEN", "")
        self.from_number = os.getenv("TWILIO_WHATSAPP_FROM")

    async def send_whatsapp_message(self, phone: str, message: str) -> None:
        if not self.account_sid or not self.auth_token or not self.from_number:
            logger.warning("Twilio credentials not configured. Skipping notification.")
            return

        url = f"https://api.twilio.com/2010-04-01/Accounts/{self.account_sid}/Messages.json"
        if not phone.startswith("+"):
            phone = f"+972{phone.lstrip('0')}"

        payload = {
            "From": self.from_number,
            "To": f"whatsapp:{phone}",
            "Body": message,
        }

        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.post(
                    url,
                    data=payload,
                    auth=(self.account_sid, self.auth_token),
                )
                response.raise_for_status()
        except httpx.HTTPStatusError as e:
            logger.error("Twilio API error: %s — %s", e.response.status_code, e.response.text)
        except httpx.RequestError as e:
            logger.error("Twilio request failed: %s", str(e))


@lru_cache
def get_notification_service() -> NotificationService:
    return NotificationService()
