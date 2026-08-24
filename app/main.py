from fastapi import FastAPI, Depends
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
import random
import string

from app.database import get_db, engine
from app import models

models.Base.metadata.create_all(bind=engine)

app = FastAPI()

def generate_short_code():
    return ''.join(random.choices(string.ascii_letters + string.digits, k=6))

@app.get("/")
def home():
    return {"message": "URL Shortener is running!"}

@app.post("/shorten")
def shorten_url(url: str, db: Session = Depends(get_db)):
    code = generate_short_code()
    new_url = models.URL(short_code=code, original_url=url)
    db.add(new_url)
    db.commit()
    return {"short_code": code, "short_url": f"http://127.0.0.1:8000/{code}"}

@app.get("/{short_code}")
def redirect(short_code: str, db: Session = Depends(get_db)):
    url = db.query(models.URL).filter(models.URL.short_code == short_code).first()
    if not url:
        return {"error": "Short code not found"}
    return RedirectResponse(url=url.original_url)