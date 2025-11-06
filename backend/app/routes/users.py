"""
User routes for profile management
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models.user import User
from app.models.book import Book
from app.schemas import UserResponse, BookResponse
from app.utils.auth import get_current_user

router = APIRouter(prefix="/api/users", tags=["Users"])

@router.get("/me", response_model=UserResponse)
def get_current_user_profile(current_user: User = Depends(get_current_user)):
    """Get current user profile"""
    return UserResponse.from_orm(current_user)

@router.get("/me/books", response_model=List[BookResponse])
def get_my_books(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all books listed by current user"""
    books = db.query(Book).filter(Book.seller_id == current_user.id).order_by(Book.created_at.desc()).all()
    
    result = []
    for book in books:
        book_dict = {
            "id": book.id,
            "title": book.title,
            "author": book.author,
            "category": book.category,
            "price": book.price,
            "description": book.description,
            "image_url": book.image_url,
            "seller_id": book.seller_id,
            "seller_name": current_user.name,
            "seller_contact": current_user.contact_no,
            "created_at": book.created_at,
            "updated_at": book.updated_at
        }
        result.append(BookResponse(**book_dict))
    
    return result
