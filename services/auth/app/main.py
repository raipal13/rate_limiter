from fastapi import FastAPI, Depends, HTTPException, Header
from sqlalchemy.orm import Session
from app.database import get_db, engine
from app import models, schemas
from app.utils import generate_api_key, PLAN_LIMITS
from app.security import hash_password, verify_password
from app.sessions import create_session, get_session, delete_session
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    models.Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="Auth Service", version="1.0.0", lifespan=lifespan)

@app.get("/health")
def health():
    return {"status": "ok", "service": "auth"}


# ---- session dependency ----

def get_current_user(authorization: str = Header(...), db: Session = Depends(get_db)) -> models.User:
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or malformed Authorization header")
    token = authorization.removeprefix("Bearer ")
    session = get_session(token)
    if not session:
        raise HTTPException(status_code=401, detail="Invalid or expired session")
    user = db.query(models.User).filter(models.User.id == session["user_id"]).first()
    if not user:
        raise HTTPException(status_code=401, detail="User no longer exists")
    return user


# ---- signup ----

@app.post("/signup", response_model=schemas.SignupResponse, status_code=201)
def signup(req: schemas.SignupRequest, db: Session = Depends(get_db)):
    existing = db.query(models.User).filter(models.User.email == req.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    user = models.User(
        email=req.email,
        password_hash=hash_password(req.password),
        company_name=req.company_name,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return schemas.SignupResponse(id=user.id, email=user.email, company_name=user.company_name)


# ---- login ----

@app.post("/login", response_model=schemas.LoginResponse)
def login(req: schemas.LoginRequest, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == req.email).first()
    if not user or not verify_password(req.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    token = create_session(user.id, user.email,user.is_admin)
    return schemas.LoginResponse(session_token=token)


# ---- logout ----

@app.post("/logout")
def logout(authorization: str = Header(...)):
    token = authorization.removeprefix("Bearer ")
    delete_session(token)
    return {"detail": "Logged out"}


# ---- validate-session (gateway calls this for account-scoped requests) ----

@app.get("/validate-session")
def validate_session(authorization: str = Header(...)):
    token = authorization.removeprefix("Bearer ")
    session = get_session(token)
    if not session:
        raise HTTPException(status_code=401, detail="Invalid or expired session")
    return session


# ---- register a new API key ----

@app.post("/register", response_model=schemas.RegisterResponse, status_code=201)
def register(
    req: schemas.RegisterKeyRequest,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    api_key = generate_api_key()
    limit = PLAN_LIMITS[req.plan]

    db_key = models.APIKey(
        user_id=current_user.id,
        label=req.label,
        api_key=api_key,
        plan=req.plan,
        requests_per_minute=limit,
    )
    db.add(db_key)
    db.commit()
    db.refresh(db_key)

    return schemas.RegisterResponse(
        id=db_key.id,
        label=db_key.label,
        company_name=current_user.company_name,
        email=current_user.email,
        api_key=api_key,
        plan=db_key.plan,
        requests_per_minute=limit,
        message="Registration successful. Keep your API key safe.",
    )


# ---- validate  (API key check not session check) ----

@app.get("/validate", response_model=schemas.ValidateResponse)
def validate(x_api_key: str = Header(...), db: Session = Depends(get_db)):
    key = db.query(models.APIKey).filter(
        models.APIKey.api_key == x_api_key,
        models.APIKey.is_active == True
    ).first()
    if not key:
        return schemas.ValidateResponse(valid=False)
    
    return schemas.ValidateResponse(
        valid=True,
        user_id=key.user_id,
        company_name=key.owner.company_name,   # now comes from the related User
        plan=key.plan,
        requests_per_minute=key.requests_per_minute
    )


# ---- revoke ----

@app.delete("/revoke", response_model=schemas.RevokeResponse)
def revoke(x_api_key: str = Header(...), db: Session = Depends(get_db)):
    key = db.query(models.APIKey).filter(models.APIKey.api_key == x_api_key).first()
    if not key:
        raise HTTPException(status_code=404, detail="API key not found")
    key.is_active = False
    db.commit()
    return schemas.RevokeResponse(message="API key revoked successfully")