from fastapi import FastAPI
from app.database import engine, Base
from app.routes import router

app = FastAPI(
    title="Support Ticketing System API"
)

Base.metadata.create_all(bind=engine)

app.include_router(router)


@app.get("/")
def home():
    return {
        "message": "Support Ticketing System API Running Successfully"
    }