import os
import sqlite3
import secrets
import string
from datetime import datetime
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, AnyUrl

DB_PATH = os.path.join("/app/data", "shorturl.db")
ALPHABET = string.ascii_letters + string.digits

app = FastAPI(title="Short URL Service")

class ShortenIn(BaseModel):
    url: AnyUrl

def get_db():
    os.makedirs("/app/data", exist_ok=True)
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

@app.on_event("startup")
def init_db():
    with get_db() as db:
        db.execute("""
        CREATE TABLE IF NOT EXISTS links (
            short_id TEXT PRIMARY KEY,
            full_url TEXT NOT NULL,
            created_at TEXT NOT NULL,
            clicks INTEGER NOT NULL DEFAULT 0
        )
        """)
        db.commit()

def gen_id():
    return "".join(secrets.choice(ALPHABET) for _ in range(7))

@app.post("/shorten")
def shorten(data: ShortenIn, request: Request):
    short_id = gen_id()
    with get_db() as db:
        db.execute(
            "INSERT INTO links VALUES (?,?,?,0)",
            (short_id, str(data.url), datetime.utcnow().isoformat())
        )
        db.commit()
    return {
        "short_id": short_id,
        "short_url": f"{request.base_url}{short_id}",
        "url": data.url
    }

@app.get("/{short_id}")
def redirect(short_id: str):
    with get_db() as db:
        row = db.execute("SELECT full_url FROM links WHERE short_id=?", (short_id,)).fetchone()
        if not row:
            raise HTTPException(404)
        db.execute("UPDATE links SET clicks = clicks + 1 WHERE short_id=?", (short_id,))
        db.commit()
        return RedirectResponse(row["full_url"])

@app.get("/stats/{short_id}")
def stats(short_id: str):
    with get_db() as db:
        row = db.execute("SELECT * FROM links WHERE short_id=?", (short_id,)).fetchone()
        if not row:
            raise HTTPException(404)
        return dict(row)