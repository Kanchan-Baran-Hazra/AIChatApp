from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi import Request, HTTPException, status, Depends
from .utils import decode_access_token
from ...database.redis.utills import is_jti_blocked
from typing import List


class TokenBearer(HTTPBearer):
    """
    Custom HTTP Bearer class for validating JWT access tokens in FastAPI.
    This class can be used as a dependency in routes that require authentication.
    """
    # pass

    def __init__(self, auto_error: bool = True):
        super().__init__(auto_error=auto_error)

    async def __call__(self, request:Request) -> HTTPAuthorizationCredentials:

        credentials = await super().__call__(request)
        token = credentials.credentials
        

        if not self.token_valid(token):  # Debugging statement to check the token value
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Invalid or expire the token"
            )
        
        token_data=decode_access_token(token)

        self.veryfy_token(token_data)
        # print("hello")
        # 1. AUTOMATIC CHECK: Looks at Upstash instantly without passing extra variables
        if await is_jti_blocked(token_data['jti']):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token has been revoked or invalidated."
            )

        return token_data


    def token_valid(self, token: str) -> bool:
        """
        Validates the JWT token by decoding it and checking its claims.
        Returns True if the token is valid, False otherwise.
        """
        try:
            payload = decode_access_token(token)
            # Additional checks can be added here (e.g., check user status, roles, etc.)
            return True
        except HTTPException:
            return False
    
    def veryfy_token(self,token_data:dict):
        """
        Placeholder method for additional token verification logic.
        Subclasses can override this method to implement specific checks (e.g., access vs refresh token).
        """
        raise NotImplementedError("please implement the veryfy_token method in the subclass to verify the token type (access or refresh).")
        


class AccessTokenBearer(TokenBearer):
    """
    Specialized TokenBearer that ensures the token is an access token (not a refresh token).
    This can be used in routes that specifically require access tokens.
    """
    def veryfy_token(self,token_data:dict):
        if token_data['refresh']:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Please provide an access token only."
            )
        
class RefreshTokenBearer(TokenBearer):
    """
    Specialized TokenBearer that ensures the token is a refresh token.
    This can be used in routes that specifically require refresh tokens.
    """
    def veryfy_token(self,token_data:dict):
        if not token_data['refresh']:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Please provide a refresh token only."
            )




class RoleChacker:
    """
    Placeholder class for role-based access control (RBAC) checks.
    You can implement methods here to check user roles/permissions based on the token data.
    """
    def __init__(self, required_role: List[str]):
        self.required_role = required_role

    def __call__(self, token_data: dict=Depends(AccessTokenBearer())):
        # Implement your role checking logic here based on the token_data and self.required_role
        # For example, you might check if token_data['user']['role'] is in self.required_role
        if token_data['user'].get('role') not in self.required_role:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have the necessary permissions to access this resource."
            )
        
    