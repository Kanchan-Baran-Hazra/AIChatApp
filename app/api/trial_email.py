from fastapi import APIRouter, FastAPI, BackgroundTasks, status
from jinja2 import FileSystemLoader, Environment
from pydantic import BaseModel, EmailStr
from typing import List
from ..services.email_service import send_email_in_background
from pathlib import Path


email_route=APIRouter()


# # 1. Initialize Jinja2 to look inside your 'templates' directory
# # (Adjust "templates" path if your router file is deep inside a subfolder)
# # 1. Get the absolute path to your project root (E:\1Altimade_chatbot)
# # .parent.parent.parent goes up from app/api/filename.py to the root folder
# BASE_DIR = Path(__file__).resolve().parent.parent.parent

# # 2. Join it directly to the 'templates' folder inside 'app'
# # This creates an absolute path like: E:\1Altimade_chatbot\app\templates
# TEMPLATES_DIR = BASE_DIR / "app" / "templates"
# print(f"📂 Jinja2 will load templates from: {TEMPLATES_DIR}")  # Debug print to confirm path

# # 3. Pass that absolute path directly into Jinja2
# templates_env = Environment(loader=FileSystemLoader(str(TEMPLATES_DIR)))


# # A Pydantic schema to validate the incoming API request body
# class UserNotificationRequest(BaseModel):
#     emails: List[EmailStr]
#     subject: str
#     message: str

# @email_route.post("/notify-users", status_code=status.HTTP_202_ACCEPTED)
# async def notify_users_route(
#     payload: UserNotificationRequest, 
#     background_tasks: BackgroundTasks # 👈 FastAPI injects this automatically
# ):
#     """
#     This route receives the data, triggers the email in the background, 
#     and instantly returns a response to the client.
#     """
#     # 2. Load your HTML file from the template folder
#     template = templates_env.get_template("email_temp1.html")
    
#     # 1. Prepare your email content body (HTML or Plain Text)
#     # html_content = f"""
#     # <html>
#     #     <body>
#     #         <h2>System Notification</h2>
#     #         <p>{payload.message}</p>
#     #         <br>
#     #         <small>This is an automated email. Please do not reply.</small>
#     #     </body>
#     # </html>
#     # """

#     # 3. Render it by passing your payload message directly into the template
#     html_content = template.render(payload_message=payload.message)
    
#     # 2. Call your function and pass the background_tasks object into it
#     send_email_in_background(
#         background_tasks=background_tasks,
#         subject=payload.subject,
#         recipients=payload.emails,
#         body=html_content,
#         is_html=True
#     )
    
#     # 3. Return a quick response so the frontend user doesn't experience lag
#     return {
#         "status": "success", 
#         "message": "Email job has been successfully queued in the background."
#     }