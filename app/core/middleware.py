from fastapi import FastAPI, Request, HTTPException, status
import time
import logging
from starlette.middleware.cors import CORSMiddleware
from starlette.middleware.trustedhost import TrustedHostMiddleware
from starlette.middleware.sessions import SessionMiddleware
from..core.config import Config

# 1. Configure the logger
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    # handlers=[
    #     logging.FileHandler("app.log"), # This saves logs to a file named app.log
    #     # logging.StreamHandler()         # This keeps printing them to your terminal
    # ]
)
logger = logging.getLogger("api_logger")



def RegisterMiddleware(app: FastAPI):
    # @app.middleware("http")
    # async def add_process_time_header(request: Request, call_next):
    #     # Collect request metadata before processing
    #     start_time = time.time()
    #     method = request.method
    #     path = request.url.path
    #     client_host = request.client.host if request.client else "unknown"
        
    #     logger.info(f"🚀 Incoming request: {method} {path} from {client_host}")
        
    #     try:
    #         # Pass the request down the pipeline to your routes
    #         response = await call_next(request)
            
    #         # Calculate process time
    #         process_time = (time.time() - start_time) * 1000  # in milliseconds
    #         status_code = response.status_code
            
    #         # Log successful or client-side managed requests (2xx, 3xx, 4xx)
    #         if status_code >= 400:
    #             logger.warning(f"⚠️ Completed: {method} {path} -> Status {status_code} | Took {process_time:.2f}ms")
    #         else:
    #             logger.info(f"✅ Completed: {method} {path} -> Status {status_code} | Took {process_time:.2f}ms")
                
    #         return response
    
    #     except Exception as e:
    #         # Catch unexpected server crashes, log them, and re-raise
    #         process_time = (time.time() - start_time) * 1000
    #         logger.error(f"❌ Crashed: {method} {path} -> Exception: {str(e)} | Failed after {process_time:.2f}ms")
    #         raise e
        
    @app.middleware("http")
    async def add_security_headers(request: Request, call_next):
        response = await call_next(request)
        
        # Add common security headers
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        
        return response
    
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"], 
        allow_methods=["*"], 
        allow_headers=["*"]
    )

    app.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=["localhost","127.0.0.1"]  # Adjust this to your domain in production for security
    )

    # 1. Add Session Middleware (Required by Authlib to track OAuth states)
    # Change 'YOUR_SECRET_KEY' to a long, random string in production
    app.add_middleware(
        SessionMiddleware,
        secret_key=Config.SESSION_SECRET_KEY
    )

