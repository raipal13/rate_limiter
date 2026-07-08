from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.sql import func
from app.database import Base

class APIKey(Base):
    __tablename__ = "api_keys"

    id = Column(Integer, primary_key=True, index=True)
    company_name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)
    api_key = Column(String, unique=True, nullable=False, index=True)
    plan = Column(String, default="free")        # free / premium
    is_active = Column(Boolean, default=True)
    requests_per_minute = Column(Integer, default=10)
    created_at = Column(DateTime(timezone=True), server_default=func.now())