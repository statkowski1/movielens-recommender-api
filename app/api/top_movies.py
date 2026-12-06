from fastapi import APIRouter, Depends, Query
from app.db import get_db
from sqlalchemy import text

router = APIRouter()

@router.get('/top-movies')
async def top_movies(k: int = Query(10, ge=1, le=100), db = Depends(get_db)):
    sql_query = text("""
        WITH top_movie_rank AS (
            SELECT
                movie_id,
                COUNT(*) AS popularity,
                RANK() OVER (ORDER BY COUNT(*) DESC) AS movie_ranking
            FROM rating
            GROUP BY movie_id
            LIMIT :k
        )
        SELECT
            *
        FROM top_movie_rank tmp
        INNER JOIN movie m ON tmp.movie_id = m.movie_id;
""") 
    top_movies = await db.execute(sql_query, {'k': k})

    return top_movies.mappings().all()
