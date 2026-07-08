from fastapi import FastAPI, Depends, HTTPException, Header
from sqlalchemy.orm import Session
from app.database import get_db, engine
from app import models, schemas
from app.utils import generate_api_key, PLAN_LIMITS

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Auth Service", version="1.0.0")

@app.get("/health")
def health():
    return {"status": "ok", "service": "auth"}

@app.post("/register", response_model=schemas.RegisterResponse)
def register(req: schemas.RegisterRequest, db: Session = Depends(get_db)):
    # Check if email already registered
    existing = db.query(models.APIKey).filter(
        models.APIKey.email == req.email
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    api_key = generate_api_key()
    limit = PLAN_LIMITS[req.plan]

    db_key = models.APIKey(
        company_name=req.company_name,
        email=req.email,
        api_key=api_key,
        plan=req.plan,
        requests_per_minute=limit
    )
    db.add(db_key)
    db.commit()
    db.refresh(db_key)

    return schemas.RegisterResponse(
        company_name=db_key.company_name,
        email=db_key.email,
        api_key=api_key,
        plan=db_key.plan,
        requests_per_minute=limit,
        message="Registration successful. Keep your API key safe."
    )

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
        company_name=key.company_name,
        plan=key.plan,
        requests_per_minute=key.requests_per_minute
    )

@app.delete("/revoke", response_model=schemas.RevokeResponse)
def revoke(x_api_key: str = Header(...), db: Session = Depends(get_db)):
    key = db.query(models.APIKey).filter(
        models.APIKey.api_key == x_api_key
    ).first()

    if not key:
        raise HTTPException(status_code=404, detail="API key not found")

    key.is_active = False
    db.commit()

    return schemas.RevokeResponse(message="API key revoked successfully")