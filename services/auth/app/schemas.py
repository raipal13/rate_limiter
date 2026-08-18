from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Literal

# class RegisterRequest(BaseModel):
#     company_name: str
#     email: EmailStr
#     plan: Literal["free", "premium"] = "free"
class RegisterKeyRequest(BaseModel):
    label: str = "default"
    plan: str = "free"

class RegisterResponse(BaseModel):
    id: int
    label: str
    company_name: str
    email: str
    api_key: str
    plan: str
    requests_per_minute: int
    message: str

class ValidateResponse(BaseModel):
    valid: bool
    user_id: int | None = None
    company_name: str | None = None
    plan: str | None = None
    requests_per_minute: int | None = None

class RevokeResponse(BaseModel):
    message: str
    
class SignupRequest(BaseModel):
    email: EmailStr
    password: str
    company_name: str

class SignupResponse(BaseModel):
    id: int
    email: str
    company_name: str

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class LoginResponse(BaseModel):
    session_token: str