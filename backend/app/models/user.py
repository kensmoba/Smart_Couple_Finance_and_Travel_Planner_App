"""
User ORM model representing each partner in the couple.
"""

from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Integer, String

from backend.app.database import Base


class User(Base):
    """Represents a partner account in the couple finance workspace."""

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(150), unique=True, index=True, nullable=False)
    # TODO: Add hashed_password & role fields when implementing JWT authentication
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
