import smtplib
import ssl
from email.message import EmailMessage

from app.core.config import settings


def send_otp(to: str, code: str) -> None:
    message = EmailMessage()
    message["Subject"] = "Your Krikbuzz password reset code"
    message["From"] = settings.SMTP_USER
    message["To"] = to
    message.set_content(
        f"Your code is {code}. It expires in 10 minutes.\n\n"
        "If you did not ask to reset your password, ignore this email."
    )
    with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=20) as server:
        server.starttls(context=ssl.create_default_context())
        server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
        server.send_message(message)
