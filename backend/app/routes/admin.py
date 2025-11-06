"""
Admin routes for managing users and books
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models.user import User
from app.models.book import Book
from app.schemas import UserResponse, BookResponse
from app.utils.auth import get_current_admin

router = APIRouter(prefix="/api/admin", tags=["Admin"])

@router.get("/users", response_model=List[UserResponse])
def get_all_users(
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get all users (admin only)"""
    users = db.query(User).order_by(User.created_at.desc()).all()
    return [UserResponse.from_orm(user) for user in users]

@router.get("/books", response_model=List[BookResponse])
def get_all_books_admin(
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get all books (admin only)"""
    books = db.query(Book).order_by(Book.created_at.desc()).all()
    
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
            "seller_name": book.seller.name,
            "seller_contact": book.seller.contact_no,
            "created_at": book.created_at,
            "updated_at": book.updated_at
        }
        result.append(BookResponse(**book_dict))
    
    return result

@router.delete("/books/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_book_admin(
    book_id: int,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Delete any book (admin only)"""
    book = db.query(Book).filter(Book.id == book_id).first()
    
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Book not found"
        )
    
    db.delete(book)
    db.commit()
    
    return None

@router.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user_admin(
    user_id: int,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Delete any user (admin only)"""
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Prevent admin from deleting themselves
    if user.id == current_admin.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete your own admin account"
        )
    
    db.delete(user)
    db.commit()
    
    return None
