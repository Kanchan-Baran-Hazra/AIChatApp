from datetime import timedelta

from fastapi import APIRouter, HTTPException, status, Depends
from typing import List
from .schemas import (
    UpdateUser,
    UserRegister,
    ReturnUser,
    UserLogin,
    RefreshTokenResponse,
)
from ...database.db import get_db
from sqlalchemy.ext.asyncio.session import AsyncSession
from .service import UserService
import uuid
from .utils import create_access_token, decode_access_token, verify_password
from ...core.config import Config
from fastapi.responses import JSONResponse
from .dependancy import AccessTokenBearer, RefreshTokenBearer, RoleChacker
from ...database.redis.utills import block_jwt_id, is_jti_blocked

user_route = APIRouter()

user_service = UserService()

access_token_bearer = AccessTokenBearer()
refresh_token_bearer = RefreshTokenBearer()
role_controle = Depends(RoleChacker(
    required_role=["admin"]
) ) # Example usage of the RoleChecker with required roles


@user_route.post(
    "/register", response_model=ReturnUser, status_code=status.HTTP_201_CREATED
)
async def register_user(
    user_data: UserRegister, session: AsyncSession = Depends(get_db)
):
    new_user = await user_service.create_user(session, user_data)
    return {
        "uid": new_user.uid,
        "username": new_user.username,
        "email": new_user.email,
        "profile_url": new_user.profile_url,
        # Convert the datetime object to a string manually
        "created_at": new_user.created_at.strftime("%Y-%m-%d %H:%M:%S"),
        "message": "User registered successfully!",
    }


@user_route.post("/login")
async def login_for_access_token(
    form_data: UserLogin, session: AsyncSession = Depends(get_db)
):
    """
    Authenticate a user via email and password, returning a secure JWT access token.
    which in our system is the user's email address.
    """
    # 1. Look up the user by their email address
    user = await user_service.get_user_by_email(session=session, email=form_data.email)

    # 2. Check if the user exists and verify their plain password against the database hash
    if not user or not verify_password(form_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # 4. Generate the JWT token payload map
    access_token = create_access_token(
        data={"sub": user.email, "user_uid": str(user.uid), "role": user.role}
    )

    refresh_token = create_access_token(
        data={"sub": user.email, "user_uid": str(user.uid), "role": user.role},
        expires_delta=timedelta(
            minutes=Config.REFRESH_TOKEN_EXPIRE_MINUTES
        ),  # Longer expiration for refresh token
        refresh_token=True,
    )

    # 5. Return a strict, valid OAuth2 compliant Bearer response object
    return JSONResponse(
        content={
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "user": {
                "uid": str(user.uid),
                "email": user.email,
                "username": user.username,
            },
        }
    )


@user_route.post("/refresh", response_model=RefreshTokenResponse)
async def refresh_access_token(token_data: dict = Depends(refresh_token_bearer)):
    """
    Gating Endpoint: Accepts a valid refresh token via the Auth header
    and returns a fresh access token.
    """
    # Optional: Check if user is still active/not banned in your Database here
    # user = db.get_user(token_data["username"])
    # if not user.is_active: raise HTTPException(...)

    new_access_token = create_access_token(data=token_data["user"])

    return {"access_token": new_access_token, "token_type": "bearer"}


@user_route.post("/logout")
async def logout(payload: dict = Depends(access_token_bearer)):
    jti = payload.get("jti")
    exp = payload.get("exp")

    # Automatically bans the JTI until its original expiration timestamp runs out
    await block_jwt_id(jti=jti, exp_timestamp=exp)

    return {"message": "Successfully logged out. Token invalidated."}


@user_route.get("/me")
async def get_profile(
    payload: dict = Depends(access_token_bearer),
    session: AsyncSession = Depends(get_db),
    _=[role_controle],
):
    """
    Returns the profile data of the currently logged-in user.
    """
    current_user = await user_service.get_current_user(payload, session)
    # print(current_user)
    return {
        "uid": current_user.uid,
        "email": current_user.email,
        "name": current_user.username,
        "created_at": current_user.created_at,
    }


@user_route.get("/data")
def user_data(user_details=Depends(access_token_bearer)):
    print(user_details)
    return {"message": "This is a protected route that requires a valid access token."}
