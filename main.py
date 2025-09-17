from fastapi import FastAPI
from app.db.connect import app_name
from app.api.v1.contacts import router as contacts_router

app = FastAPI(title=app_name, version="1.0.0")

app.include_router(contacts_router, prefix="/api/v1")
