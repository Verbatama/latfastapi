from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import sqlite3
from typing import Any, Optional
from database import get_db_conn

class Book(BaseModel):
    title : str
    author: str
    pages: int
    publisher: str
    country: str

class ApiResource(BaseModel):
    status: bool
    message: str
    resource: Any

class BookPatch(BaseModel):
    title: Optional[str] = None
    author: Optional[str] = None
    pages: Optional[int] = None
    publisher: Optional[str] = None
    country: Optional[str] = None

app = FastAPI()

@app.on_event("startup")
def db_init():
    conn = get_db_conn()
    cursor = conn.cursor()
    create_table = """
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            pages INTEGER NOT NULL,
            publisher TEXT NOT NULL,
            country TEXT NOT NULL  

        );
"""
    cursor.execute(create_table)
    conn.commit()
    conn.close()

@app.get("/books", response_model=ApiResource)
def get_books():
    conn = get_db_conn()
    cursor = conn.cursor()
    query = """ SELECT * FROM books"""
    rows = cursor.execute(query).fetchall()
    if not rows:
        return {
            "status": False,
            "message": "No books found",
            "resource": []
        }
    
    books = [dict(row) for row in rows ]
    return {
        "status": True,
        "message": "GET all books success",
        "resource": books
        
    }
    
@app.get("/books/{book_id}", response_model=ApiResource)
def get_books_id(book_id: int):
    conn = get_db_conn()
    cursor = conn.cursor()
    row = cursor.execute("SELECT * FROM books WHERE id =?", (book_id,)).fetchone()
    conn.close()
    if row is None:
        raise HTTPException(status_code=404, detail="Book not found")
    return{
        "status": True,
        "message": "Get book by id success",
        "resource": dict(row)
    }
@app.post("/books", response_model=ApiResource)
def post_books(book: Book):
    conn = get_db_conn()
    cursor = conn.cursor()
    row = cursor.execute("INSERT INTO books (title, author, pages, publisher, country) VALUES (?,?,?,?,?)", 
    (book.title, book.author, book.pages, book.publisher, book.country,))
    conn.commit()
    book_id = cursor.lastrowid 
    conn.close()

    return{
        "status": True,
        "message": "POST book success",
        "resource":{
            "id": book_id,
            **book.dict()
        }

    }

@app.put("/books/{book_id}", response_model=ApiResource)
def put_books_id(book_id: int, book: Book):
    conn = get_db_conn()
    cursor = conn.cursor()
    row = cursor.execute("SELECT * FROM books WHERE id =?", (book_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Book not found")
    
    cursor.execute(
        "UPDATE books SET title =?, author =?, pages =?, publisher =?, country =? WHERE id =?",
        (book.title, book.author, book.pages, book.publisher, book.country, book_id)
    )
    conn.commit()
    update_row = cursor.execute("SELECT * FROM books WHERE id =?", (book_id,)).fetchone()
    conn.close()
    
    return{
        "status": True,
        "message": "UPDATE Success",
        "resource":{
            "id": book_id,
            **dict(update_row)
        }
    }

@app.patch("/books/{book_id}", response_model=ApiResource)
def patch_books_id(book_id: int, book: BookPatch):
    conn = get_db_conn()
    cursor = conn.cursor()
    row = conn.execute("SELECT * FROM books WHERE id =?", (book_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Book not found")
    data = dict(row)
    for key, value in book.dict(exclude_unset=True).items():
        data[key] = value
        cursor.execute(
        """
        UPDATE books
        SET title = ?, author = ?, pages = ?, publisher = ?, country = ?
        WHERE id = ?
        """,
        (
            data["title"],
            data["author"],
            data["pages"],
            data["publisher"],
            data["country"],
            book_id
        )
    )
    conn.commit()
    conn.close()

    return{
        "status": True,
        "message": "PATCH Success",
        "resource": data
        }

@app.delete("/books/{book_id}", response_model=ApiResource)
def delete_books(book_id: int):
    conn = get_db_conn()
    cursor = conn.cursor()
    row = cursor.execute("SELECT * FROM books WHERE id =?", (book_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Book not found")
    cursor.execute("DELETE FROM books WHERE id =? ", (book_id,))
    conn.commit()
    conn.close()
    return{
        "status": True,
        "message": "Delete Success",
        "resource": {
            "id": book_id,
            **dict(row)
        }
    }


    
 