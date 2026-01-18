from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from fastapi.middleware.cors import CORSMiddleware
from fastapi_limiter import FastAPILimiter
from fastapi_limiter.depends import RateLimiter
import redis.asyncio as redis
from sqlalchemy.orm import Session
from datetime import timedelta
from .models import Base, User, Credential
from .database import engine, get_db
from .security import create_access_token, verify_password, get_password_hash, verify_token
from .utils import encrypt_cred, decrypt_cred
from .ai_risk import calculate_risk_score
from pydantic import BaseModel
import os

# Create all tables on startup
Base.metadata.create_all(bind=engine)

app = FastAPI(title="CyberDudeBivash SecureVault", version="1.0.0")

# CORS for potential frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Rate limiting setup (Redis)
redis_client = redis.Redis.from_url("redis://redis:6379/0")

@app.on_event("startup")
async def startup_event():
    await FastAPILimiter.init(redis_client)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

class UserIn(BaseModel):
    username: str
    password: str

class UserOut(BaseModel):
    username: str

class CredentialIn(BaseModel):
    name: str
    value: str

class CredentialOut(BaseModel):
    name: str
    encrypted_value: str
    risk_score: float

@app.post("/register", response_model=UserOut)
def register(user: UserIn, db: Session = Depends(get_db)):
    hashed_password = get_password_hash(user.password)
    new_user = User(username=user.username, hashed_password=hashed_password)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {"username": new_user.username}

@app.post("/token")
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == form_data.username).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=30)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/credentials/", response_model=CredentialOut, dependencies=[Depends(RateLimiter(times=5, seconds=60))])
def create_credential(
    cred: CredentialIn,
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    user = verify_token(token, db)
    encrypted = encrypt_cred(cred.value, user.id)
    new_cred = Credential(
        name=cred.name,
        encrypted_value=encrypted,
        owner_id=user.id
    )
    db.add(new_cred)
    db.commit()
    db.refresh(new_cred)
    risk_score = calculate_risk_score(user.id, "create")
    return {
        "name": new_cred.name,
        "encrypted_value": new_cred.encrypted_value,
        "risk_score": risk_score
    }

@app.get("/credentials/{cred_id}", response_model=CredentialOut)
def get_credential(
    cred_id: int,
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    user = verify_token(token, db)
    cred = db.query(Credential).filter(
        Credential.id == cred_id,
        Credential.owner_id == user.id
    ).first()
    if not cred:
        raise HTTPException(status_code=404, detail="Credential not found")
    risk_score = calculate_risk_score(user.id, "access")
    return {
        "name": cred.name,
        "encrypted_value": cred.encrypted_value,
        "risk_score": risk_score
    }

@app.get("/health")
def health():
    return {"status": "healthy", "authority": "CyberDudeBivash™"}

# © 2026 CyberDudeBivash Pvt. Ltd.