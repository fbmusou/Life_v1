"""
Life Archive — Service functions for book records.
"""
from typing import Optional
from sqlalchemy.orm import Session
from app.models.book import Book
from app.schemas.book import BookCreate, BookUpdate


def create_book(db: Session, schema: BookCreate) -> Book:
    book = Book(**schema.model_dump())
    db.add(book)
    db.commit()
    db.refresh(book)
    return book


def get_book(db: Session, book_id: int) -> Optional[Book]:
    return db.query(Book).filter(Book.id == book_id).first()


def get_book_by_entry(db: Session, entry_id: int) -> Optional[Book]:
    return db.query(Book).filter(Book.entry_id == entry_id).first()


def update_book(db: Session, book: Book, schema: BookUpdate) -> Book:
    for field, value in schema.model_dump(exclude_unset=True).items():
        setattr(book, field, value)
    db.commit()
    db.refresh(book)
    return book


def list_books(db: Session, status: Optional[str] = None, limit: int = 50, offset: int = 0):
    q = db.query(Book)
    if status:
        q = q.filter(Book.status == status)
    return q.order_by(Book.updated_at.desc()).limit(limit).offset(offset).all()
