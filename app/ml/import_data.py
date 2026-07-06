import pandas as pd
from app.database import SessionLocal, Movie, Rating, User
import re

def import_movies():
    """Import movies from CSV to database"""
    db = SessionLocal()
    
    movies_df = pd.read_csv("data/ml-latest-small/movies.csv")
    
    for _, row in movies_df.iterrows():
        # Extract year from title
        year_match = re.search(r'\((\d{4})\)', row['title'])
        year = int(year_match.group(1)) if year_match else None
        
        movie = Movie(
            id=row['movieId'],
            title=row['title'],
            genres=row['genres'],
            year=year
        )
        db.merge(movie)  # merge instead of add (handles duplicates)
    
    db.commit()
    db.close()
    print(f"Imported {len(movies_df)} movies")

def import_ratings():
    """Import ratings from CSV"""
    db = SessionLocal()
    
    ratings_df = pd.read_csv("data/ml-latest-small/ratings.csv")
    
    # Create users first
    unique_users = ratings_df['userId'].unique()
    for user_id in unique_users:
        user = User(
            id=user_id,
            username=f"user_{user_id}",
            email=f"user_{user_id}@example.com"
        )
        db.merge(user)
    
    # Import ratings (take first 10k for speed)
    for _, row in ratings_df.head(10000).iterrows():
        rating = Rating(
            user_id=row['userId'],
            movie_id=row['movieId'],
            rating=row['rating']
        )
        db.add(rating)
    
    db.commit()
    db.close()
    print(f"Imported {min(10000, len(ratings_df))} ratings")

if __name__ == "__main__":
    import_movies()
    import_ratings()