from fastapi import APIRouter, Depends, HTTPException
from app.db import get_db
from sqlalchemy import text

router = APIRouter()

@router.get('/movie/{movie_id}')
async def get_movie(movie_id: int, db = Depends(get_db)):
    sql_query = text('SELECT * FROM movie WHERE movie_id = (:movie_id);')
    result_movie = await db.execute(sql_query, {'movie_id': movie_id})
    movie = result_movie.mappings().first()

    if movie is None:
        raise HTTPException(404, 'Movie not found')

    return movie
