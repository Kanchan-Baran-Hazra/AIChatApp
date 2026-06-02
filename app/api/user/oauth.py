import os
from fastapi import FastAPI, Request,HTTPException,status,Depends
from fastapi.responses import HTMLResponse, RedirectResponse
from authlib.integrations.starlette_client import OAuth
from fastapi import APIRouter
from ...core.config import Config
from sqlalchemy.ext.asyncio import AsyncSession
from ...database.db import get_db
from .service import UserService


oauth_router = APIRouter()

oauth = OAuth()
oauth.register(
    name='google',
    client_id=Config.OAUTH2_CLIENT_ID,
    client_secret=Config.OAUTH2_CLIENT_SECRET,
    server_metadata_url='https://accounts.google.com/.well-known/openid-configuration',
    client_kwargs={
        'scope': 'openid email profile'
    }
)



@oauth_router.get("/login")
async def login(request: Request):
    # This automatically generates the Google login URL and redirects the user
    # 'auth' is the name of our callback route below
    redirect_uri = request.url_for('auth')
    return await oauth.google.authorize_redirect(request, redirect_uri)



@oauth_router.get("/callback")
async def auth(request: Request, session: AsyncSession = Depends(get_db)):
    try:
        # Catch the token response from Google
        token = await oauth.google.authorize_access_token(request)
    except Exception as error:
        return HTMLResponse(f"Authentication failed: {error}", status_code=400)
    
    # Extract user profile data
    user_info = token.get('userinfo')
    if not user_info:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not retrieve user details from Google."
        )
    
    request.session['user'] = dict(user_info)
    user = await UserService().oauth_register_or_login(request, session, user_info)
    # This automatically serializes the dict to JSON with a 200 OK status
    return user