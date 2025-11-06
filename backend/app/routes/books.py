"""
Book routes for CRUD operations
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.models.book import Book
from app.models.user import User
from app.schemas import BookCreate, BookUpdate, BookResponse
from app.utils.auth import get_current_user

router = APIRouter(prefix="/api/books", tags=["Books"])

@router.get("/", response_model=List[BookResponse])
def get_books(
    search: Optional[str] = Query(None, description="Search by title, author, or category"),
    category: Optional[str] = Query(None, description="Filter by category"),
    db: Session = Depends(get_db)
):
    """Get all books with optional search and filter"""
    query = db.query(Book)
    
    # Apply search filter
    if search:
        search_filter = f"%{search}%"
        query = query.filter(
            (Book.title.ilike(search_filter)) |
            (Book.author.ilike(search_filter)) |
            (Book.category.ilike(search_filter))
        )
    
    # Apply category filter
    if category:
        query = query.filter(Book.category.ilike(f"%{category}%"))
    
    books = query.order_by(Book.created_at.desc()).all()
    
    # Format response with seller information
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

@router.get("/{book_id}", response_model=BookResponse)
def get_book(book_id: int, db: Session = Depends(get_db)):
    """Get a specific book by ID"""
    book = db.query(Book).filter(Book.id == book_id).first()
    
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Book not found"
        )
    
    return BookResponse(
        id=book.id,
        title=book.title,
        author=book.author,
        category=book.category,
        price=book.price,
        description=book.description,
        image_url=book.image_url,
        seller_id=book.seller_id,
        seller_name=book.seller.name,
        seller_contact=book.seller.contact_no,
        created_at=book.created_at,
        updated_at=book.updated_at
    )

@router.post("/", response_model=BookResponse, status_code=status.HTTP_201_CREATED)
def create_book(
    book_data: BookCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new book listing (authenticated users only)"""
    new_book = Book(
        title=book_data.title,
        author=book_data.author,
        category=book_data.category,
        price=book_data.price,
        description=book_data.description,
        image_url=book_data.image_url,
        seller_id=current_user.id
    )
    
    db.add(new_book)
    db.commit()
    db.refresh(new_book)
    
    return BookResponse(
        id=new_book.id,
        title=new_book.title,
        author=new_book.author,
        category=new_book.category,
        price=new_book.price,
        description=new_book.description,
        image_url=new_book.image_url,
        seller_id=new_book.seller_id,
        seller_name=current_user.name,
        seller_contact=current_user.contact_no,
        created_at=new_book.created_at,
        updated_at=new_book.updated_at
    )

@router.put("/{book_id}", response_model=BookResponse)
def update_book(
    book_id: int,
    book_data: BookUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update a book listing (only by owner)"""
    book = db.query(Book).filter(Book.id == book_id).first()
    
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Book not found"
        )
    
    # Check if user is the owner
    if book.seller_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this book"
        )
    
    # Update fields
    update_data = book_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(book, field, value)
    
    db.commit()
    db.refresh(book)
    
    return BookResponse(
        id=book.id,
        title=book.title,
        author=book.author,
        category=book.category,
        price=book.price,
        description=book.description,
        image_url=book.image_url,
        seller_id=book.seller_id,
        seller_name=current_user.name,
        seller_contact=current_user.contact_no,
        created_at=book.created_at,
        updated_at=book.updated_at
    )

@router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_book(
    book_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a book listing (only by owner)"""
    book = db.query(Book).filter(Book.id == book_id).first()
    
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Book not found"
        )
    
    # Check if user is the owner
    if book.seller_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this book"
        )
    
    db.delete(book)
    db.commit()
    
    return None
