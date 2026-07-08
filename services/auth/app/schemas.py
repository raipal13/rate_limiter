from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Literal

class RegisterRequest(BaseModel):
    company_name: str
    email: EmailStr
    plan: Literal["free", "premium"] = "free"

class RegisterResponse(BaseModel):
    company_name: str
    email: str
    api_key: str
    plan: str
    requests_per_minute: int
    message: str

class ValidateResponse(BaseModel):
    valid: bool
    company_name: str | None = None
    plan: str | None = None
    requests_per_minute: int | None = None

class RevokeResponse(BaseModel):
    message: str