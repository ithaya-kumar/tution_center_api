import os
import smtplib
from email.message import EmailMessage
from dotenv import load_dotenv

load_dotenv()

SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER", "")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")


class EmailSendError(Exception):
    """Raised when sending an email via SMTP fails."""


def send_email_via_smtp(to_email: str, subject: str, body: str) -> None:
    """Send a plain-text email using Gmail SMTP with STARTTLS."""
    if not SMTP_USER or not SMTP_PASSWORD:
        raise EmailSendError("SMTP credentials are not configured in .env.")

    msg = EmailMessage()
    msg["From"] = SMTP_USER
    msg["To"] = to_email
    msg["Subject"] = subject
    msg.set_content(body)

    try:
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=15) as server:
            server.ehlo()
            server.starttls()
            server.ehlo()
            server.login(SMTP_USER, SMTP_PASSWORD)
            server.send_message(msg)
    except smtplib.SMTPAuthenticationError as exc:
        raise EmailSendError("SMTP authentication failed. Check SMTP_USER and SMTP_PASSWORD.") from exc
    except smtplib.SMTPException as exc:
        raise EmailSendError("Failed to send email due to an SMTP error.") from exc
    except OSError as exc:
        raise EmailSendError("Could not connect to the SMTP server.") from exc
