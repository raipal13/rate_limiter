from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database import get_db, engine
from app import models, schemas
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    models.Base.metadata.create_all(bind=engine)
    yield

app = FastAPI(title="Analytics Service", version="1.0.0", lifespan=lifespan)

@app.get("/health")
def health():
    return {"status": "ok", "service": "analytics"}

@app.post("/log", response_model=schemas.LogResponse)
def log_request(req: schemas.LogRequest, db: Session = Depends(get_db)):
    entry = models.RequestLog(
        user_id=req.user_id,
        api_key=req.api_key,
        endpoint=req.endpoint,
        status_code=req.status_code
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry

@app.get("/top-users", response_model=list[schemas.TopUser])
def top_users(limit: int = 5, db: Session = Depends(get_db)):
    results = db.query(
        models.RequestLog.api_key,
        func.count(models.RequestLog.id).label("total_requests")
    ).group_by(models.RequestLog.api_key)\
     .order_by(func.count(models.RequestLog.id).desc())\
     .limit(limit).all()

    return [schemas.TopUser(api_key=r.api_key, total_requests=r.total_requests)
            for r in results]

@app.get("/endpoint-stats", response_model=list[schemas.EndpointStat])
def endpoint_stats(user_id:int, db: Session = Depends(get_db)):
    results = db.query(
        models.RequestLog.endpoint,
        func.count(models.RequestLog.id).label("total_requests")
    ).filter(models.RequestLog.user_id == user_id)\
    .group_by(models.RequestLog.endpoint)\
     .order_by(func.count(models.RequestLog.id).desc()).all()

    return [schemas.EndpointStat(endpoint=r.endpoint, total_requests=r.total_requests)
            for r in results]

@app.get("/summary")
def summary(user_id: int, db: Session = Depends(get_db)):
    total = db.query(func.count(models.RequestLog.id))\
               .filter(models.RequestLog.user_id == user_id).scalar()
    success = db.query(func.count(models.RequestLog.id))\
                .filter(models.RequestLog.user_id == user_id, models.RequestLog.status_code == 200).scalar()
    blocked = db.query(func.count(models.RequestLog.id))\
                .filter(models.RequestLog.user_id == user_id, models.RequestLog.status_code == 429).scalar()

    return {
        "total_requests": total,
        "successful": success,
        "rate_limited": blocked,
        "success_rate": f"{round((success / total * 100), 1)}%" if total else "0%"
    }