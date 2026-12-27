import smtplib
import ssl
from email.message import EmailMessage

import requests

from app.core.config import settings


def email_configured() -> bool:
    return bool(settings.SMTP_USER and (settings.BREVO_API_KEY or settings.SMTP_PASSWORD))


def send_otp(to: str, code: str) -> None:
    message = EmailMessage()
    message["Subject"] = "Your Krikbuzz password reset code"
    message["From"] = settings.SMTP_USER
    message["To"] = to
    message.set_content(
        f"Your code is {code}. It expires in 10 minutes.\n\n"
        "If you did not ask to reset your password, ignore this email."
    )
    if settings.BREVO_API_KEY:
        requests.post(
            "https://api.brevo.com/v3/smtp/email",
            headers={"api-key": settings.BREVO_API_KEY},
            json={
                "sender": {"name": "Krikbuzz Live", "email": settings.SMTP_USER},
                "to": [{"email": to}],
                "subject": message["Subject"],
                "textContent": message.get_content(),
            },
            timeout=20,
        ).raise_for_status()
        return
    with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=20) as server:
        server.starttls(context=ssl.create_default_context())
        server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
        server.send_message(message)
