from fastapi import FastAPI
import models
from database import engine
from routers import auth, posts, profile


def create_app(db_engine=engine):
    models.Base.metadata.create_all(bind=db_engine)
    app = FastAPI(title="Piazza API", version="1.0.0")

    app.include_router(auth.router, prefix="/auth")
    app.include_router(profile.router, prefix="/profile")
    app.include_router(posts.router)  

    @app.get("/health")
    def health_check():
        return {"status": "healthy"}

    @app.get("/")
    def home():
        return {"message": "Piazza API V2 is running"}

    return app