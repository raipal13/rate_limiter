from contextlib import asynccontextmanager
import httpx
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from app.limiter import is_rate_limited
from app.config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.http_client = httpx.AsyncClient(timeout=10.0)
    yield
    await app.state.http_client.aclose()


app = FastAPI(title="Gateway Service", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

SKIP_PATHS = {
    "/health",
    "/docs",
    "/openapi.json",
    "/redoc",
    "/auth/signup",
    "/auth/login",
    "/auth/logout",
    "/auth/register",
    "/auth/validate-session",
}

# Any path under here requires a valid session (not an API key).
SESSION_PATH_PREFIXES = ("/analytics/",)

# Subset of session-authed paths that additionally require is_admin.
ADMIN_PATHS = {"/analytics/top-users"}


@app.get("/health")
def health():
    return {"status": "ok", "service": "gateway"}


async def log_to_analytics(user_id: int, client: httpx.AsyncClient, api_key: str, endpoint: str, status_code: int):
    try:
        await client.post(
            "http://analytics:8002/log",
            json={"user_id": user_id, "api_key": api_key, "endpoint": endpoint, "status_code": status_code},
            timeout=2.0,
        )
    except Exception:
        pass


@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next):
    if request.url.path in SKIP_PATHS or request.method == "OPTIONS":
        return await call_next(request)

    if request.url.path.startswith(SESSION_PATH_PREFIXES):
        authorization = request.headers.get("authorization")
        if not authorization:
            return JSONResponse(status_code=401, content={"detail": "Missing session token"})

        async with httpx.AsyncClient() as client:
            try:
                resp = await client.get(
                    f"{settings.auth_service_url}/validate-session",
                    headers={"authorization": authorization},
                )
                session_data = resp.json()
            except Exception:
                return JSONResponse(status_code=503, content={"detail": "Auth service unavailable"})

        if resp.status_code != 200:
            return JSONResponse(status_code=401, content={"detail": "Invalid or expired session"})

        if request.url.path in ADMIN_PATHS and not session_data.get("is_admin"):
            return JSONResponse(status_code=403, content={"detail": "Admin access required"})

        # Resolved server-side from the session — never trust a client-supplied user_id.
        request.state.user_id = session_data.get("user_id")

        return await call_next(request)

    api_key = request.headers.get("x-api-key")
    if not api_key:
        return JSONResponse(status_code=401, content={"detail": "Missing API key"})

    client = request.app.state.http_client

    try:
        resp = await client.get(
            f"{settings.auth_service_url}/validate",
            headers={"x-api-key": api_key},
        )
        data = resp.json()
    except Exception:
        return JSONResponse(status_code=503, content={"detail": "Auth service unavailable"})

    if not data.get("valid"):
        return JSONResponse(status_code=401, content={"detail": "Invalid API key"})

    limit_data = await is_rate_limited(api_key, data["requests_per_minute"])
    if not limit_data["allowed"]:
        await log_to_analytics(data["user_id"], client, api_key, request.url.path, 429)
        return JSONResponse(
            status_code=429,
            content={"detail": "Rate limit exceeded. Try again in 60 seconds."},
            headers={"X-RateLimit-Remaining": "0"},
        )

    response = await call_next(request)
    response.headers["X-RateLimit-Remaining"] = str(limit_data["remaining"])
    response.headers["X-RateLimit-Limit"] = str(limit_data["limit"])

    await log_to_analytics(data["user_id"], client, api_key, request.url.path, response.status_code)
    return response


@app.get("/ping")
async def ping():
    """Test endpoint any valid API key can hit this."""
    return {"message": "request passed through gateway!"}


async def _proxy(service: str, path: str, request: Request):
    from app.config import SERVICE_ROUTES

    base_url = SERVICE_ROUTES.get(service)
    if not base_url:
        return JSONResponse(status_code=404, content={"detail": f"No backend registered for service '{service}'"})

    target_url = f"{base_url}/{path}"
    forward_headers = dict(request.headers)
    forward_headers.pop("host", None)

    # Inject the gateway-resolved identity for session-authed services (e.g. analytics).
    # This overwrites any client-supplied x-user-id — analytics must never trust the client for this.
    user_id = getattr(request.state, "user_id", None)
    if user_id is not None:
        forward_headers["x-user-id"] = str(user_id)
    else:
        forward_headers.pop("x-user-id", None)

    body = await request.body()

    client = request.app.state.http_client
    try:
        backend_response = await client.request(
            method=request.method,
            url=target_url,
            headers=forward_headers,
            params=request.query_params,
            content=body,
        )
    except httpx.RequestError:
        return JSONResponse(status_code=503, content={"detail": f"Service '{service}' is unavailable"})

    response_content = None
    if backend_response.content:
        try:
            response_content = backend_response.json()
        except ValueError:
            response_content = backend_response.text

    return JSONResponse(
        status_code=backend_response.status_code,
        content=response_content,
        headers={"X-Proxied-By": "gateway"},
    )


@app.get("/{service}/{path:path}", operation_id="proxy_get")
async def proxy_get(service: str, path: str, request: Request):
    return await _proxy(service, path, request)


@app.post("/{service}/{path:path}", operation_id="proxy_post")
async def proxy_post(service: str, path: str, request: Request):
    return await _proxy(service, path, request)


@app.put("/{service}/{path:path}", operation_id="proxy_put")
async def proxy_put(service: str, path: str, request: Request):
    return await _proxy(service, path, request)


@app.patch("/{service}/{path:path}", operation_id="proxy_patch")
async def proxy_patch(service: str, path: str, request: Request):
    return await _proxy(service, path, request)


@app.delete("/{service}/{path:path}", operation_id="proxy_delete")
async def proxy_delete(service: str, path: str, request: Request):
    return await _proxy(service, path, request)