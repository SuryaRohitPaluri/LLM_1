from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel, validator
from typing import List, Optional
from app.database import get_db, Rating, User, Movie
from datetime import datetime

router = APIRouter(prefix="/api/ratings", tags=["ratings"])

# Pydantic models
class RatingCreate(BaseModel):
    user_id: int
    movie_id: int
    rating: float

    @validator('rating')
    def validate_rating(cls, v):
        if v < 0.5 or v > 5.0:
            raise ValueError('Rating must be between 0.5 and 5.0')
        # Round to nearest 0.5
        return round(v * 2) / 2

class RatingResponse(BaseModel):
    id: int
    user_id: int
    movie_id: int
    rating: float
    timestamp: datetime
    class Config:
        from_attributes = True

# POST: Submit a rating
@router.post("/", response_model=RatingResponse)
def create_rating(rating_data: RatingCreate, db: Session = Depends(get_db)):
    """Submit a movie rating"""
    
    # Check user exists
    user = db.query(User).filter(User.id == rating_data.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Check movie exists
    movie = db.query(Movie).filter(Movie.id == rating_data.movie_id).first()
    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")

    # Check if rating already exists (update instead of duplicate)
    existing = db.query(Rating).filter(
        Rating.user_id == rating_data.user_id,
        Rating.movie_id == rating_data.movie_id
    ).first()

    if existing:
        # Update existing rating
        existing.rating = rating_data.rating
        existing.timestamp = datetime.utcnow()
        db.commit()
        db.refresh(existing)
        return existing
    
    # Create new rating
    new_rating = Rating(
        user_id=rating_data.user_id,
        movie_id=rating_data.movie_id,
        rating=rating_data.rating
    )
    db.add(new_rating)
    db.commit()
    db.refresh(new_rating)
    return new_rating

# GET: Get all ratings for a user
@router.get("/user/{user_id}", response_model=List[RatingResponse])
def get_user_ratings(user_id: int, db: Session = Depends(get_db)):
    """Get all ratings submitted by a user"""
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    ratings = db.query(Rating).filter(Rating.user_id == user_id).all()
    return ratings

# GET: Get all ratings for a movie
@router.get("/movie/{movie_id}", response_model=List[RatingResponse])
def get_movie_ratings(movie_id: int, db: Session = Depends(get_db)):
    """Get all ratings for a specific movie"""
    
    movie = db.query(Movie).filter(Movie.id == movie_id).first()
    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")

    ratings = db.query(Rating).filter(Rating.movie_id == movie_id).all()
    return ratings

# DELETE: Remove a rating
@router.delete("/{rating_id}")
def delete_rating(rating_id: int, db: Session = Depends(get_db)):
    """Delete a rating"""
    
    rating = db.query(Rating).filter(Rating.id == rating_id).first()
    if not rating:
        raise HTTPException(status_code=404, detail="Rating not found")

    db.delete(rating)
    db.commit()
    return {"message": "Rating deleted successfully"}

    