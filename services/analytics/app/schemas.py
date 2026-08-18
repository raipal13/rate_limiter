from pydantic import BaseModel
from datetime import datetime

class LogRequest(BaseModel):
    user_id: int
    api_key: str
    endpoint: str
    status_code: int

class LogResponse(BaseModel):
    id: int
    user_id: int
    api_key: str
    endpoint: str
    status_code: int
    created_at: datetime

    class Config:
        from_attributes = True

class TopUser(BaseModel):
    api_key: str
    total_requests: int

class EndpointStat(BaseModel):
    endpoint: str
    total_requests: int