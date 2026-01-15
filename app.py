# sentinelstream.py
# --------------------------------------------------
# SentinelStream - High Throughput Transaction Guard
# --------------------------------------------------

import joblib
import redis
import requests
import numpy as np
from datetime import datetime
from fastapi import FastAPI, Depends, HTTPException, BackgroundTasks
from pydantic import BaseModel, Field
from sqlalchemy import create_engine, Column, Integer, Float, String, DateTime
from sqlalchemy.orm import sessionmaker, declarative_base, Session

# =========================
# CONFIGURATION
# =========================
DATABASE_URL = "postgresql://postgres:password@localhost/sentinel"
REDIS_URL = "redis://localhost:6379"
WEBHOOK_URL = "https://merchant/callback"
FRAUD_THRESHOLD = 0.7

# =========================
# DATABASE SETUP
# =========================
engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

# =========================
# REDIS
# =========================
redis_client = redis.Redis.from_url(REDIS_URL, decode_responses=True)

# =========================
# ML MODEL LOAD
# =========================
model = joblib.load("fraud_model.pkl")

# =========================
# DATABASE MODELS
# =========================
class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    balance = Column(Float)
    home_country = Column(String)

class Transaction(Base):
    __tablename__ = "transactions"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer)
    amount = Column(Float)
    location = Column(String)
    status = Column(String)
    risk_score = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)

class FraudRule(Base):
    __tablename__ = "fraud_rules"
    id = Column(Integer, primary_key=True)
    min_amount = Column(Float)
    blocked_country = Column(String)

# =========================
# SCHEMAS
# =========================
class TransactionRequest(BaseModel):
    user_id: int
    amount: float = Field(gt=0)
    location: str
    idempotency_key: str

class TransactionResponse(BaseModel):
    status: str
    risk_score: float

# =========================
# UTILS
# =========================
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def check_idempotency(key: str):
    if redis_client.exists(key):
        raise HTTPException(status_code=409, detail="Duplicate transaction detected")
    redis_client.setex(key, 60, "processed")

def evaluate_rules(amount, location, user, rules):
    for rule in rules:
        if amount > rule.min_amount and location != user.home_country:
            return True
    return False

def ml_score(amount):
    features = np.array([[amount]])
    return float(model.predict_proba(features)[0][1])

def send_webhook(payload):
    try:
        requests.post(WEBHOOK_URL, json=payload, timeout=2)
    except Exception:
        pass  # retry system can be added later

# =========================
# FASTAPI APP
# =========================
app = FastAPI(title="SentinelStream – Fraud Detection Engine")

@app.post("/transaction", response_model=TransactionResponse)
def process_transaction(
    tx: TransactionRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    # Idempotency check
    check_idempotency(tx.idempotency_key)

    # Fetch user
    user = db.query(User).filter(User.id == tx.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Rule engine
    rules = db.query(FraudRule).all()
    rule_flag = evaluate_rules(tx.amount, tx.location, user, rules)

    # ML scoring
    risk_score = ml_score(tx.amount)

    # Decision
    status = "DECLINED" if rule_flag or risk_score > FRAUD_THRESHOLD else "APPROVED"

    # Ledger write (IMMUTABLE)
    transaction = Transaction(
        user_id=tx.user_id,
        amount=tx.amount,
        location=tx.location,
        status=status,
        risk_score=risk_score
    )
    db.add(transaction)
    db.commit()

    # Async webhook
    background_tasks.add_task(
        send_webhook,
        {"user_id": tx.user_id, "status": status, "risk": risk_score}
    )

    return TransactionResponse(status=status, risk_score=risk_score)

# =========================
# INIT DB (RUN ONCE)
# =========================
def init_db():
    Base.metadata.create_all(bind=engine)

# Uncomment below line for first-time setup
# init_db()
