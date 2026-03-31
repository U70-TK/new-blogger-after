from fastapi import APIRouter, Depends, HTTPException, Body
from sqlmodel import Session, select
from fastapi.security import OAuth2PasswordRequestForm
from ..database import get_session
from ..models import User
from ..schemas import Token, UserCreate
from ..auth import hash_password, verify_password, create_access_token

router = APIRouter()


@router.post('/register')
def register(user_in: UserCreate, session: Session = Depends(get_session)):
    # basic validation
    if len(user_in.username) < 3 or len(user_in.password) < 6:
        raise HTTPException(status_code=400, detail='username must be >=3 and password >=6 chars')
    stmt = select(User).where(User.username == user_in.username)
    existing = session.exec(stmt).first()
    if existing:
        raise HTTPException(status_code=400, detail='Username already taken')
    user = User(username=user_in.username, password_hash=hash_password(user_in.password), bio=user_in.bio)
    session.add(user)
    session.commit()
    session.refresh(user)
    return {"id": user.id, "username": user.username}


@router.post('/login', response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), session: Session = Depends(get_session)):
    stmt = select(User).where(User.username == form_data.username)
    user = session.exec(stmt).first()
    if not user or not verify_password(form_data.password, user.password_hash):
        raise HTTPException(status_code=401, detail='Invalid credentials')
    token = create_access_token({"sub": user.username})
    return {"access_token": token, "token_type": "bearer"}


@router.post('/login_json', response_model=Token)
def login_json(payload: dict = Body(...), session: Session = Depends(get_session)):
    username = payload.get('username')
    password = payload.get('password')
    if not username or not password:
        raise HTTPException(status_code=400, detail='username and password required')
    stmt = select(User).where(User.username == username)
    user = session.exec(stmt).first()
    if not user or not verify_password(password, user.password_hash):
        raise HTTPException(status_code=401, detail='Invalid credentials')
    token = create_access_token({"sub": user.username})
    return {"access_token": token, "token_type": "bearer"}
