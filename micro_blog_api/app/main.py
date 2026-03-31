import os
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import SQLModel
from .database import engine, init_db
from .routers import auth, posts, users

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("microblog")

app = FastAPI(title="MicroBlog API")

# Allow requests from all origins for development; restrict in production
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(posts.router, prefix="/posts", tags=["posts"])
app.include_router(users.router, prefix="/users", tags=["users"])


@app.on_event("startup")
def on_startup():
    logger.info("Initializing database")
    init_db()


@app.get("/health")
def health():
    return {"status": "ok"}
