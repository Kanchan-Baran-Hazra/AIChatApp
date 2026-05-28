import logging
from fastapi import BackgroundTasks
from fastapi_mail import ConnectionConfig, FastMail, MessageSchema, MessageType
from fastapi_mail.errors import ConnectionErrors
from pydantic import EmailStr
from typing import List
from ..core.config import Config

# Setup a logger to see errors in your console/log files
logger = logging.getLogger("app.email")

# 1. Define your SMTP configuration
# In production, replace these strings with os.getenv("VARIABLE_NAME")
mail_config = ConnectionConfig(
    MAIL_USERNAME=Config.MAIL_USERNAME,
    MAIL_PASSWORD=Config.MAIL_PASSWORD,  # Use an App Password, not your real password
    MAIL_FROM=Config.MAIL_FROM,
    MAIL_PORT=Config.MAIL_PORT,
    MAIL_SERVER=Config.MAIL_SERVER,
    MAIL_STARTTLS=True,
    MAIL_SSL_TLS=False,
    USE_CREDENTIALS=True,
    VALIDATE_CERTS=True,
)


# 1. The actual background worker function doing the heavy lifting
async def _execute_send_email(message: MessageSchema):
    """Internal function that executes the actual network call and handles errors."""
    fm = FastMail(mail_config)
    try:
        # Just call send_message directly; fastapi-mail handles the connection context automatically now
        await fm.send_message(message)
        logger.info(f"✅ Email successfully sent to {message.recipients}")
        
    except ConnectionErrors as ce:
        # Handles SMTP connection issues, bad credentials, or server timeouts
        logger.error(f"❌ SMTP Connection Error while sending email: {ce}")
    except Exception as e:
        # Handles any other unexpected exceptions (e.g., formatting issues)
        logger.error(f"❌ Unexpected Error while sending email: {e}")


# 2. The public function you call from your API endpoints
def send_email_in_background(
    background_tasks: BackgroundTasks,
    subject: str,
    recipients: List[EmailStr],
    body: str,
    is_html: bool = True
):
    """Prepares the message layout and queues it onto the background worker."""
    message = MessageSchema(
        subject=subject,
        recipients=recipients,
        body=body,
        subtype=MessageType.html if is_html else MessageType.plain
    )

    # Instead of handing off fm.send_message directly, 
    # we hand off our error-managed internal wrapper function.
    background_tasks.add_task(_execute_send_email, message)