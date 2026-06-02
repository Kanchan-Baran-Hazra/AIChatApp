import os
import json
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import asyncio
from ...core.config import Config

# Configuration from environment variables
SMTP_SERVER = Config.MAIL_SERVER # Default to Gmail's SMTP server
SMTP_PORT = int(Config.MAIL_PORT)
EMAIL_ADDRESS = Config.MAIL_FROM
EMAIL_PASSWORD = Config.MAIL_PASSWORD # Use an App Password, not your master password!

async def send_email(to_email: str, subject: str, body: str) -> str:
    """
    Send a plain text email to a specified recipient securely via SMTP.

    Args:
        to_email: The recipient's email address (e.g., 'example@domain.com').
        subject: The subject line of the email.
        body: The main text content/body of the email.
    """
    if not EMAIL_ADDRESS or not EMAIL_PASSWORD:
        return '{"error": "Email credentials (MCP_EMAIL_ADDRESS/MCP_EMAIL_PASSWORD) are not configured on the server."}'
    print("email service called")
    try:
        # Create message container
        msg = MIMEMultipart()
        msg['From'] = EMAIL_ADDRESS
        msg['To'] = to_email
        msg['Subject'] = subject
        msg.attach(MIMEText(body, 'plain'))

        # Run the synchronous smtplib operations inside an executor to keep it truly async
        def _send():
            with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
                server.starttls() # Secure the connection
                server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
                server.sendmail(EMAIL_ADDRESS, to_email, msg.as_string())

        # Execute in thread pool so the server loop doesn't freeze
        await asyncio.to_thread(_send)

        return json.dumps({
            "status": "success",
            "message": f"Email successfully sent to {to_email}",
            "subject": subject
        }, indent=2)

    except smtplib.SMTPAuthenticationError:
        return '{"error": "Authentication failed. Please verify your email and App Password."}'
    except Exception as e:
        return f'{{"error": "Failed to send email: {str(e)}"}}'