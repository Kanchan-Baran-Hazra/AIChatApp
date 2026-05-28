from sqlalchemy import select
import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from app.api.user.models import User
from .schemas import UserRegister
from fastapi import HTTPException, status
from .utils import hash_password,verify_password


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