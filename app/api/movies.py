from fastapi import APIRouter, Depends, Query
from app.db import get_db
from sqlalchemy import text
from enum import StrEnum

router = APIRouter()

class GenreNameChoice(StrEnum):
    ACTION = 'Action'
    ADVENTURE = 'Adventure'
    ANIMATION = 'Animation'
    CHILDREN = 'Children'
    COMEDY = 'Comedy'
    CRIME = 'Crime'
    DOCUMENTARY = 'Documentary'
    DRAMA = 'Drama'
    FANTASY = 'Fantasy'
    FILM_NOIR = 'Film-Noir'
    HORROR = 'Horror'
    IMAX = 'IMAX'
    MUSICAL = 'Musical'
    MYSTERY = 'Mystery'
    ROMANCE = 'Romance'
    SCI_FI = 'Sci-Fi'
    THRILLER = 'Thriller'
    WAR = 'War'
    WESTERN = 'Western'
    NO_GENRES_LISTED = '(no genres listed)'

@router.get('/movies')
async def get_movies(genre_name: GenreNameChoice, movie_year: int, limit: int = Query(10, ge=1, le=100), db = Depends(get_db)):
    sql_query = text("""
        SELECT
            *
        FROM movie m
        INNER JOIN movie_genre mg ON m.movie_id = mg.movie_id
        INNER JOIN genre g ON mg.genre_id = g.genre_id
        WHERE g.genre_name = :genre_name AND m.release_year = :movie_year
        LIMIT :limit;
    """)
    result_movies = await db.execute(sql_query, {'genre_name': genre_name, 'movie_year': movie_year, 'limit': limit})

    return result_movies.mappings().all()
