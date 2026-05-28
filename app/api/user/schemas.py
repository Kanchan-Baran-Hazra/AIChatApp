from  pydantic import BaseModel, EmailStr
import uuid
from datetime import datetime
from typing import Optional

# from sqlmodel import String

class UserRegister(BaseModel):
    username:str
    email:EmailStr
    password:str
    role: Optional[str] = "user"  # Default role is "user", can be overridden during registration

class ReturnUser(BaseModel):
    uid: uuid.UUID
    username:str
    email:str
    created_at: datetime
    profile_url:Optional[str]=None
    message:str

class UpdateUser(BaseModel):
    uid:uuid.UUID
    username:Optional[str]=None
    email:Optional[str]=None

class UserLogin(BaseModel):
    email:EmailStr
    password:str

class RefreshTokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"