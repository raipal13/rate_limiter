import json
import redis
from app.config import settings
from app.security import generate_session_token

r = redis.Redis(host=settings.redis_host, port=settings.redis_port, db=0, decode_responses=True)

SESSION_TTL_SECONDS = 60 * 60 * 24

def create_session(user_id: int, email: str, is_admin: bool) -> str:
    token = generate_session_token()
    r.setex(
        f"session:{token}",
        SESSION_TTL_SECONDS,
        json.dumps({"user_id": user_id, "email": email, "is_admin": is_admin})
    )
    return token

def get_session(token: str) -> dict | None:
    data = r.get(f"session:{token}")
    return json.loads(data) if data else None

def delete_session(token: str) -> None:
    r.delete(f"session:{token}")