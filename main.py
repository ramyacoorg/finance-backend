from fastapi import FastAPI
from database import engine, Base
import model
from apis import users, records, dashboard

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Finance Data Processing and Access Control Backend",
    description="A backend system for managing financial records with role based access control",
    version="1.0.0"
)

app.include_router(users.router)
app.include_router(records.router)
app.include_router(dashboard.router)

@app.get("/")
def home():
    return {
        "message": "Welcome to Finance Backend API",
        "version": "1.0.0",
        "docs": "Visit /docs to see all available APIs"
    }