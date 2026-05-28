from passlib.context import CryptContext
import os
import jwt
from fastapi import HTTPException, status
from datetime import datetime, timedelta
from ...core.config import Config
import uuid

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str) -> str:
        """Securely hash a plain text password using passlib bcrypt."""
        return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
        """
        Verify an incoming plain text password against the stored hash.
        You will need this function later when you build the login/auth route!
        """
        return pwd_context.verify(plain_password, hashed_password)

def create_access_token(data: dict, expires_delta: timedelta=None,refresh_token: bool=False) -> str:
        payload={}
        payload['user']=data
        payload['exp']=datetime.now() + (
                expires_delta if expires_delta else timedelta(minutes=Config.ACCESS_TOKEN_EXPIRE_MINUTES)
        )
        payload['jti']=str(uuid.uuid4())
        payload['refresh']=refresh_token


        token = jwt.encode(
                payload=payload,key=Config.JWT_SECRET_KEY,algorithm=Config.JWT_ALGORITHM
        )

        return token

def decode_access_token(token: str) -> dict:
    """
    Decodes a JWT token, validates its signature and expiration, 
    and returns the payload data if valid.
    """
    try:
        # jwt.decode automatically verifies expiration (exp) and signature
        payload = jwt.decode(
              jwt=token,
              key=Config.JWT_SECRET_KEY,
              algorithms=[Config.JWT_ALGORITHM]
        )
        return payload
        
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired. Please log in again.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token. Authentication failed.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except Exception as e:
          raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=str(e),
                headers={"WWW-Authenticate": "Bearer"},
          )