from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from ..database import get_session
from ..models import User, Post

router = APIRouter()


@router.get('/{username}')
def get_profile(username: str, session: Session = Depends(get_session)):
    stmt = select(User).where(User.username == username)
    user = session.exec(stmt).first()
    if not user:
        raise HTTPException(status_code=404, detail='User not found')
    posts = session.exec(select(Post).where(Post.user_id == user.id).order_by(Post.created_at.desc())).all()
    return {"id": user.id, "username": user.username, "bio": user.bio, "posts": [{"id": p.id, "content": p.content, "created_at": p.created_at} for p in posts]}
