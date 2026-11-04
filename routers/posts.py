from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

import models
import schemas
from database import get_db
from security import get_current_user

router = APIRouter()
VALID_TOPICS = {"Politics", "Health", "Sport", "Tech"}


def helper_format_post(post: models.Post) -> dict:
    now = datetime.now(timezone.utc)
    expires_at_dt = datetime.fromisoformat(post.expires_at)
    current_status = "Live" if now < expires_at_dt else "Expired"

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
        "comments": [
            {
                "id": c.id,
                "author": c.author,
                "body": c.body,
                "created_at": c.created_at
            } for c in post.comments
        ]
    }


@router.post("/posts", response_model=schemas.PostResponse, status_code=201)
def create_post(
    post_data: schemas.PostCreate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not post_data.title.strip() or not post_data.body.strip():
        raise HTTPException(status_code=422, detail="Title and body must contain non-whitespace text.")

    if not post_data.topics or not all(t in VALID_TOPICS for t in post_data.topics):
        raise HTTPException(status_code=422, detail="Must have at least one valid topic.")

    try:
        expires_at = datetime.fromisoformat(post_data.expires_at.replace("Z", "+00:00"))
        if expires_at.tzinfo is None:
            raise ValueError("No timezone")
    except (ValueError, AttributeError):
        raise HTTPException(status_code=422, detail="Expiry timestamp must include explicit timezone.")

    created_at = datetime.now(timezone.utc)
    if expires_at <= created_at:
        raise HTTPException(status_code=422, detail="Expiry time must be later than creation time.")

    db_post = models.Post(
        author=current_user.email,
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
    return helper_format_post(db_post)


@router.get("/posts", response_model=list[schemas.PostResponse])
def get_posts(
    topic: str = Query(None),
    status: str = Query(None),
    db: Session = Depends(get_db)
):
    if topic and topic not in VALID_TOPICS:
        raise HTTPException(status_code=422, detail="Invalid topic filter")
    if status and status not in {"Live", "Expired"}:
        raise HTTPException(status_code=422, detail="Invalid status filter")

    posts = db.query(models.Post).all()
    result = []

    for post in posts:
        formatted = helper_format_post(post)
        if topic and topic not in formatted["topics"]:
            continue
        if status and status != formatted["status"]:
            continue
        result.append(formatted)

    return result


@router.get("/posts/{post_id}", response_model=schemas.PostResponse)
def get_post(post_id: int, db: Session = Depends(get_db)):
    post = db.query(models.Post).filter(models.Post.id == post_id).first()
    if post is None:
        raise HTTPException(status_code=404, detail="Post not found")
    return helper_format_post(post)


@router.put("/posts/{post_id}/reaction", status_code=200)
def set_reaction(
    post_id: int,
    reaction_data: schemas.ReactionCreate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if reaction_data.value not in {"like", "dislike"}:
        raise HTTPException(status_code=422, detail="Invalid reaction value")

    post = db.query(models.Post).filter(models.Post.id == post_id).first()
    if post is None:
        raise HTTPException(status_code=404, detail="Post not found")

    now = datetime.now(timezone.utc)
    expires_at_dt = datetime.fromisoformat(post.expires_at)
    if now >= expires_at_dt:
        raise HTTPException(status_code=409, detail="Cannot react to an expired post")

    if post.author == current_user.email:
        raise HTTPException(status_code=403, detail="Authors cannot react to their own live posts")

    existing_reaction = db.query(models.Reaction).filter(
        models.Reaction.post_id == post_id,
        models.Reaction.author == current_user.email
    ).first()

    if existing_reaction:
        if existing_reaction.value != reaction_data.value:
            if existing_reaction.value == "like":
                post.likes = max(0, post.likes - 1)
                post.dislikes += 1
            else:
                post.dislikes = max(0, post.dislikes - 1)
                post.likes += 1
            existing_reaction.value = reaction_data.value
    else:
        new_reaction = models.Reaction(
            post_id=post_id,
            author=current_user.email,
            value=reaction_data.value
        )
        db.add(new_reaction)
        if reaction_data.value == "like":
            post.likes += 1
        else:
            post.dislikes += 1

    db.commit()
    db.refresh(post)
    return {"likes": post.likes, "dislikes": post.dislikes}


@router.post("/posts/{post_id}/comments", response_model=schemas.CommentResponse, status_code=201)
def add_comment(
    post_id: int,
    comment_data: schemas.CommentCreate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not comment_data.body.strip():
        raise HTTPException(status_code=422, detail="Comment body cannot be whitespace")

    post = db.query(models.Post).filter(models.Post.id == post_id).first()
    if post is None:
        raise HTTPException(status_code=404, detail="Post not found")

    now = datetime.now(timezone.utc)
    expires_at_dt = datetime.fromisoformat(post.expires_at)
    if now >= expires_at_dt:
        raise HTTPException(status_code=409, detail="Cannot comment on an expired post")

    db_comment = models.Comment(
        post_id=post_id,
        author=current_user.email,
        body=comment_data.body.strip(),
        created_at=now.isoformat()
    )

    db.add(db_comment)
    db.commit()
    db.refresh(db_comment)
    return db_comment


@router.get("/topics/{topic}/most-active", response_model=list[schemas.PostResponse])
def get_most_active(topic: str, db: Session = Depends(get_db)):
    if topic not in VALID_TOPICS:
        raise HTTPException(status_code=422, detail="Invalid topic")

    posts = db.query(models.Post).all()
    now = datetime.now(timezone.utc)
    live_posts = []

    for post in posts:
        topics_list = post.topics.split(",")
        if topic not in topics_list:
            continue
        expires_at_dt = datetime.fromisoformat(post.expires_at)
        if now >= expires_at_dt:
            continue
        live_posts.append(post)

    if not live_posts:
        return []


    live_posts.sort(
        key=lambda p: (
            p.likes + p.dislikes,
            p.created_at,
            -p.id
        ),
        reverse=True
    )

    winner = live_posts[0]
    return [helper_format_post(winner)]