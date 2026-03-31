from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from typing import List
from ..database import get_session
from ..models import Post, User, Like
from ..schemas import PostCreate
from ..auth import get_current_user
from datetime import datetime
import logging

router = APIRouter()
logger = logging.getLogger("microblog.posts")


def post_to_dict(p: Post, session: Session):
    likes = session.exec(select(Like).where(Like.post_id == p.id)).all()
    user = session.get(User, p.user_id)
    replies = session.exec(select(Post).where(Post.parent_id == p.id).order_by(Post.created_at.asc())).all()
    return {
        "id": p.id,
        "user_id": p.user_id,
        "username": user.username if user else None,
        "content": p.content,
        "parent_id": p.parent_id,
        "created_at": p.created_at,
        "likes": len(likes),
        "replies": [
            {"id": r.id, "user_id": r.user_id, "content": r.content, "created_at": r.created_at} for r in replies
        ],
    }


@router.post('/', response_model=dict)
def create_post(payload: PostCreate, current_user: User = Depends(get_current_user), session: Session = Depends(get_session)):
    logger.info("Create post by %s", current_user.username)
    if len(payload.content) > 280:
        raise HTTPException(status_code=400, detail='Content too long')
    if payload.parent_id:
        parent = session.get(Post, payload.parent_id)
        if not parent:
            raise HTTPException(status_code=404, detail='Parent post not found')
        if parent.parent_id is not None:
            raise HTTPException(status_code=400, detail='Replies only allowed one level deep')
    post = Post(user_id=current_user.id, content=payload.content, parent_id=payload.parent_id)
    session.add(post)
    session.commit()
    session.refresh(post)
    return post_to_dict(post, session)


@router.get('/', response_model=List[dict])
def feed(limit: int = 50, skip: int = 0, session: Session = Depends(get_session)):
    # pagination supported via skip/limit
    stmt = select(Post).where(Post.parent_id == None).order_by(Post.created_at.desc()).offset(skip).limit(limit)
    posts = session.exec(stmt).all()
    out = [post_to_dict(p, session) for p in posts]
    return out


@router.get('/{post_id}', response_model=dict)
def get_post(post_id: int, session: Session = Depends(get_session)):
    p = session.get(Post, post_id)
    if not p:
        raise HTTPException(status_code=404, detail='Post not found')
    return post_to_dict(p, session)


@router.post('/{post_id}/like')
def like_post(post_id: int, current_user: User = Depends(get_current_user), session: Session = Depends(get_session)):
    post = session.get(Post, post_id)
    if not post:
        raise HTTPException(status_code=404, detail='Post not found')
    existing = session.exec(select(Like).where(Like.post_id == post_id).where(Like.user_id == current_user.id)).first()
    if existing:
        raise HTTPException(status_code=400, detail='Already liked')
    like = Like(user_id=current_user.id, post_id=post_id)
    session.add(like)
    session.commit()
    logger.info("Post %s liked by %s", post_id, current_user.username)
    return {"status": "liked"}


@router.post('/{post_id}/reply')
def reply_post(post_id: int, payload: PostCreate, current_user: User = Depends(get_current_user), session: Session = Depends(get_session)):
    parent = session.get(Post, post_id)
    if not parent:
        raise HTTPException(status_code=404, detail='Parent post not found')
    if parent.parent_id is not None:
        raise HTTPException(status_code=400, detail='Replies only allowed one level deep')
    if len(payload.content) > 280:
        raise HTTPException(status_code=400, detail='Content too long')
    post = Post(user_id=current_user.id, content=payload.content, parent_id=post_id)
    session.add(post)
    session.commit()
    session.refresh(post)
    logger.info("Reply %s created by %s", post.id, current_user.username)
    return {"id": post.id, "content": post.content, "created_at": post.created_at}
