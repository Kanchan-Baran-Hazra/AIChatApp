from typing import Optional
import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime,Integer
from sqlalchemy.orm import Mapped, mapped_column
from ...database.db import Base


class User(Base):
    __tablename__ = "users"

    uid: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    username: Mapped[str] = mapped_column(String(50), unique=False, nullable=False)
    email: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role:Mapped[str] = mapped_column(String(50), server_default="user")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, onupdate=datetime.now)
    profile_url: Mapped[Optional[str]] = mapped_column(String(512),default=None,nullable=True)

    def __repr__(self):
        return f'<User {self.username}==={self.email}>'