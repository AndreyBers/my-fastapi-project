import os
import sqlite3
from typing import Optional, List
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

DB_PATH = os.path.join("/app/data", "todo.db")
app = FastAPI(title="ToDo Service")

class ItemCreate(BaseModel):
    title: str
    description: Optional[str] = None
    completed: bool = False

class Item(ItemCreate):
    id: int

def get_db():
    os.makedirs("/app/data", exist_ok=True)
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

@app.on_event("startup")
def init_db():
    with get_db() as db:
        db.execute("""
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            completed INTEGER NOT NULL
        )
        """)
        db.commit()

@app.post("/items", response_model=Item)
def create_item(item: ItemCreate):
    with get_db() as db:
        cur = db.execute(
            "INSERT INTO items (title, description, completed) VALUES (?, ?, ?)",
            (item.title, item.description, int(item.completed))
        )
        db.commit()
        return Item(id=cur.lastrowid, **item.dict())

@app.get("/items", response_model=List[Item])
def get_items():
    with get_db() as db:
        rows = db.execute("SELECT * FROM items").fetchall()
        return [Item(**dict(r)) for r in rows]

@app.get("/items/{item_id}", response_model=Item)
def get_item(item_id: int):
    with get_db() as db:
        row = db.execute("SELECT * FROM items WHERE id=?", (item_id,)).fetchone()
        if not row:
            raise HTTPException(404)
        return Item(**dict(row))

@app.put("/items/{item_id}", response_model=Item)
def update_item(item_id: int, item: ItemCreate):
    with get_db() as db:
        db.execute(
            "UPDATE items SET title=?, description=?, completed=? WHERE id=?",
            (item.title, item.description, int(item.completed), item_id)
        )
        db.commit()
        return Item(id=item_id, **item.dict())

@app.delete("/items/{item_id}")
def delete_item(item_id: int):
    with get_db() as db:
        db.execute("DELETE FROM items WHERE id=?", (item_id,))
        db.commit()
        return {"status": "deleted"}