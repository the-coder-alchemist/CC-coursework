from datetime import datetime, timezone
from fastapi import Depends, FastAPI, HTTPException, Query
from sqlalchemy.orm import Session

import models
import schemas
from database import engine, get_db

VALID_TOPICS = {"Politics", "Health", "Sport", "Tech"}


def create_app(db_engine=engine):
    models.Base.metadata.create_all(bind=db_engine)
    app = FastAPI(title="Piazza API", version="1.0.0")

    @app.get("/")
    def home():
        return {"message": "Piazza API is running"}

    @app.post("/posts", response_model=schemas.PostResponse, status_code=201)
    def create_post(post_data: schemas.PostCreate, db: Session = Depends(get_db)):

        if not post_data.title.strip() or not post_data.body.strip():
            raise HTTPException(
                status_code=422,
                detail="Title and body must contain non-whitespace text.",
            )

        if not post_data.topics or not all(
            t in VALID_TOPICS for t in post_data.topics
        ):
            raise HTTPException(
                status_code=422,
                detail=(
                    "Must have at least one valid topic (Politics, Health, Sport,"
                    " Tech)."
                ),
            )

        try:
            expires_at = datetime.fromisoformat(
                post_data.expires_at.replace("Z", "+00:00")
            )
            if expires_at.tzinfo is None:
                raise ValueError("No timezone")
        except (ValueError, AttributeError):
            raise HTTPException(
                status_code=422,
                detail=(
                    "Expiry timestamp must be valid and include an explicit timezone."
                ),
            )

        created_at = datetime.now(timezone.utc)
        if expires_at <= created_at:
            raise HTTPException(
                status_code=422, detail="Expiry time must be later than creation time."
            )

        # Need to be modified after week4
        author = "anonymous@example.com"
        status = "Live" if created_at < expires_at else "Expired"

        db_post = models.Post(
            author=author,
            title=post_data.title.strip(),
            body=post_data.body.strip(),
            topics=",".join(post_data.topics),
            created_at=created_at.isoformat(),
            expires_at=expires_at.isoformat(),
            likes=0,
            dislikes=0,
        )

        db.add(db_post)
        db.commit()
        db.refresh(db_post)

        return {
            "id": db_post.id,
            "author": db_post.author,
            "title": db_post.title,
            "body": db_post.body,
            "topics": db_post.topics.split(","),
            "created_at": db_post.created_at,
            "expires_at": db_post.expires_at,
            "status": status,
            "likes": db_post.likes,
            "dislikes": db_post.dislikes,
            "comments": [],
        }

    @app.get("/posts", response_model=list[schemas.PostResponse])
    def get_posts(
        topic: str = Query(None),
        status: str = Query(None),
        db: Session = Depends(get_db),
    ):
        posts = db.query(models.Post).all()
        result = []
        now = datetime.now(timezone.utc)

        for post in posts:
            expires_at = datetime.fromisoformat(post.expires_at)
            current_status = "Live" if now < expires_at else "Expired"
            post_topics = post.topics.split(",")

            if topic and topic not in post_topics:
                continue
            if status and status != current_status:
                continue

            result.append({
                "id": post.id,
                "author": post.author,
                "title": post.title,
                "body": post.body,
                "topics": post_topics,
                "created_at": post.created_at,
                "expires_at": post.expires_at,
                "status": current_status,
                "likes": post.likes,
                "dislikes": post.dislikes,
                "comments": [],
            })

        return result

    @app.get("/posts/{post_id}", response_model=schemas.PostResponse)
    def get_post(post_id: int, db: Session = Depends(get_db)):
        post = db.query(models.Post).filter(models.Post.id == post_id).first()
        if post is None:
            raise HTTPException(status_code=404, detail="Post not found")

        now = datetime.now(timezone.utc)
        expires_at = datetime.fromisoformat(post.expires_at)
        current_status = "Live" if now < expires_at else "Expired"

        return {
            "id": post.id,
            "author": post.author,
            "title": post.title,
            "body": post.body,
            "topics": post.topics.split(","),
            "created_at": post.created_at,
            "expires_at": post.expires_at,
            "status": current_status,
            "likes": post.likes,
            "dislikes": post.dislikes,
            "comments": [],
        }

    return app