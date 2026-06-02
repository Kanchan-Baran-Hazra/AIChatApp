from sqlalchemy import select
import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from app.api.user.models import User
from .schemas import UserRegister
from fastapi import HTTPException, status,Request
from .utils import hash_password,verify_password
from fastapi.responses import RedirectResponse
from ...core.config import Config
from .utils import create_access_token
from datetime import timedelta


class UserService:

    async def get_user_by_email(self, session: AsyncSession, email: str) -> Optional[User]:
        """
        Fetch a single user from TiDB by their email address.
        Returns the User object if found, otherwise returns None.
        """
        query = select(User).where(User.email == email)
        result = await session.execute(query)
        
        # scalar_one_or_none() safely returns the object or None if no record exists
        return result.scalar_one_or_none()
    
    async def user_exists(self,email,session:AsyncSession) ->bool:
        user= await self.get_user_by_email(session,email)

        if user is None:
            return False
        else:
            return True

    
    async def create_user(self, session: AsyncSession, payload: UserRegister) -> User:
        """
        Business logic to validate and register a brand new user in TiDB.
        """
        
        existing_user= await self.user_exists(payload.email,session)
        
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User is already registered."
            )

        # 2. Hash the raw password strings securely
        hashed_pw = hash_password(payload.password)

        # 3. Instantiate the clean Database Model map
        new_user = User(
            username=payload.username,
            email=payload.email,
            password_hash=hashed_pw,
            role=payload.role,  # Default role, you can adjust this as needed
            # profile_url=payload.profile_url
        )

        # 4. Stage and commit changes to your TiDB Instance
        session.add(new_user)
        await session.commit()
        await session.refresh(new_user)

        return new_user
    

    async def get_current_user(
        self,
        token_data: dict,
        session:AsyncSession
    ) -> User:
        """
        Dependency to fetch the currently authenticated user from the database.
        Guarantees that the token is valid, unblocked, and the user actually exists.
        """
        # Grab the user identifier from your payload (e.g., 'user_uid' or email 'sub')
        user_payload = token_data.get("user", {})
        user_uid = user_payload.get("user_uid")
        
        if not user_uid:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token payload missing user identification identifiers."
            )
        
        try:
            # 🚨 FIX: Convert the string "123e4567-e89b..." into a real UUID object
            user_uid_uuid = uuid.UUID(user_uid)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Malformed user UID format in token."
            )
        # ✅ NEW ASYNC WAY:
        statement = select(User).where(User.uid == user_uid_uuid)
        result = await session.execute(statement)
        user = result.scalars().first()
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User associated with this token does not exist."
            )
            
        return user
    


    async def oauth_register_or_login(self,request: Request, session: AsyncSession, user_info: dict) -> User:
        """
        Business logic to handle both registration and login for OAuth users.
        If the user already exists, it returns the existing user.
        If not, it creates a new user with a random password (since they won't use it).
        """
        email = user_info.get("email")
        username = user_info.get("name")
        picture = user_info.get("picture") # Maps to profile_url
        
        # 3. Check if user already exists in your database
        existing_user = await self.get_user_by_email(session, email)
        
        if not existing_user:
            # 4. If user doesn't exist, create a new record
            new_user = User(
                username=username,
                email=email,
                profile_url=picture,
                # Because it's an OAuth login, they don't have a password. 
                # Storing an unmatchable string ensures security.
                password_hash="oauth_authenticated_via_google" 
            )
            session.add(new_user)
            await session.commit()
            await session.refresh(new_user)
            user_record = new_user
        else:
            # Optional: Update their profile picture if it changed on Google
            if existing_user.profile_url != picture:
                existing_user.profile_url = picture
                await session.commit()
                await session.refresh(existing_user)
            user_record = existing_user
    
        # 5. Save the local DB user data to the session cookie
        request.session['user'] = {
            "uid": str(user_record.uid),
            "username": user_record.username,
            "email": user_record.email,
            "role": user_record.role,
            "profile_url": user_record.profile_url
        }

         # 4. Generate the JWT token payload map
        access_token = create_access_token(
            data={"sub": user_record.email, "user_uid": str(user_record.uid), "role": user_record.role}
        )
    
        refresh_token = create_access_token(
            data={"sub": user_record.email, "user_uid": str(user_record.uid), "role": user_record.role},
            expires_delta=timedelta(
                minutes=Config.REFRESH_TOKEN_EXPIRE_MINUTES
            ),  # Longer expiration for refresh token
            refresh_token=True,
        )
        
        # 3. HOW TO SEND THE JWT TO THE FRONTEND
        # Option A: If you are using HttpOnly Cookies for your general login:
        # 6. Redirect to home page or dashboard
        response= RedirectResponse(url=Config.OAUTH2_REDIRECT_URI_FRONTEND, status_code=status.HTTP_303_SEE_OTHER)
        response.set_cookie(
            key="access_token", 
            value=f"Bearer {access_token}", 
            httponly=True
        )

        response.set_cookie(
            key="refresh_token", 
            value=f"Bearer {refresh_token}", 
            httponly=True
        )
        return response
        # Option B: If your frontend expects the token in JSON (for local storage):
        # response = RedirectResponse(url=f"/dashboard?token={your_system_jwt}")
        # return response
    
    
    
    
    



