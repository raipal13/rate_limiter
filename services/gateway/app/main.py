import httpx
from fastapi import FastAPI, Request, Security
from fastapi.responses import JSONResponse
from fastapi.security import APIKeyHeader
from app.limiter import is_rate_limited
from app.config import settings

api_key_header = APIKeyHeader(name="x-api-key", auto_error=False)

app = FastAPI(
    title="Gateway Service",
    version="1.0.0",
    dependencies=[Security(api_key_header)]
)

SKIP_PATHS = {"/health", "/docs", "/openapi.json", "/redoc"}


@app.get("/health")
def health():
    return {"status": "ok", "service": "gateway"}


@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next):
    if request.url.path in SKIP_PATHS:
        return await call_next(request)

    api_key = request.headers.get("x-api-key")
    if not api_key:
        return JSONResponse(status_code=401, content={"detail": "Missing API key"})

    async with httpx.AsyncClient() as client:
        try:
            resp = await client.get(
                f"{settings.auth_service_url}/validate",
                headers={"x-api-key": api_key}
            )
            data = resp.json()
        except Exception:
            return JSONResponse(status_code=503, content={"detail": "Auth service unavailable"})

    if not data.get("valid"):
        return JSONResponse(status_code=401, content={"detail": "Invalid API key"})

    limit_data = await is_rate_limited(api_key, data["requests_per_minute"])

    if not limit_data["allowed"]:
        return JSONResponse(
            status_code=429,
            content={"detail": "Rate limit exceeded. Try again in 60 seconds."},
            headers={"X-RateLimit-Remaining": "0"}
        )

    response = await call_next(request)
    response.headers["X-RateLimit-Remaining"] = str(limit_data["remaining"])
    response.headers["X-RateLimit-Limit"] = str(limit_data["limit"])
    return response


@app.get("/ping")
async def ping():
    """Test endpoint — any valid API key can hit this."""
    return {"message": "request passed through gateway!"}