from pydantic_settings import BaseSettings,SettingsConfigDict

class Setting(BaseSettings):

    DB_URI:str
    GROQ_API_KEY:str
    HUGGINGFACE_API_KEY:str
    TIDB_URI:str
    TIDB_SYNC_URI:str
    JWT_SECRET_KEY:str
    JWT_ALGORITHM:str
    ACCESS_TOKEN_EXPIRE_MINUTES:int
    REFRESH_TOKEN_EXPIRE_MINUTES:int
    REDIS_URI:str
    REDIS_PORT:int
    JTI_EXPIRATION_SECONDS:int
    MAIL_USERNAME:str
    MAIL_PASSWORD:str
    MAIL_FROM:str
    MAIL_PORT:int
    MAIL_SERVER:str
    SESSION_SECRET_KEY:str
    OAUTH2_CLIENT_ID:str
    OAUTH2_CLIENT_SECRET:str
    OAUTH2_REDIRECT_URI_FRONTEND:str
    CLOUDAMQP_URL:str
    CELERY_RESULT_BACKEND:str
    TAVILY_API_KEY:str
    AVIATIONSTACK_API_KEY:str
    WEATHER_API_KEY:str
    FILE_UPLOAD_PATH:str
    OPENROUTER_API_KEY:str
    QDRANT_API_KEY:str
    QDRANT_URI:str

    model_config=SettingsConfigDict(
        env_file='.env',
        extra='ignore'
    )

Config=Setting()