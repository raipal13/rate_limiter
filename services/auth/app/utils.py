import secrets

def generate_api_key(prefix: str = "sk") -> str:
    """Generate a secure random API key like sk-abc123xyz789"""
    token = secrets.token_urlsafe(32)
    return f"{prefix}-{token}"

PLAN_LIMITS = {
    "free": 10,       # 10 requests per minute
    "premium": 100,   # 100 requests per minute
}