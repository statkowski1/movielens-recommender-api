from fastapi import APIRouter, Depends, HTTPException, Query
from app.ml import load_model
from app.db import get_db
from sqlalchemy import text

router = APIRouter()

@router.get('/users/{user_id}/recommendations')
async def get_user_recommendations(user_id: int, k: int = Query(10, ge=1, le=100), db = Depends(get_db)):
    model, mappings, train_matrix_csr = load_model()

    user_id_to_idx = mappings['user_id_to_idx']
    idx_to_movie_id = mappings['idx_to_movie_id']

    if user_id not in user_id_to_idx:
        raise HTTPException(404, 'User not found')

    user_idx = user_id_to_idx[user_id]

    ids, scores = model.recommend(user_idx, train_matrix_csr[user_idx], N=k)
    movie_ids = [int(idx_to_movie_id[i]) for i in ids]

    sql_query = text('SELECT * FROM movie WHERE movie_id = ANY(:movie_ids);')
    movies_info = await db.execute(sql_query, {'movie_ids': movie_ids})
    movies_info_dict = movies_info.mappings().all()

    movies_info_key_id = {
            movie['movie_id']: {
                'movie_id': movie['movie_id'],
                'title': movie['title'],
                'release_year': movie['release_year'],
                'genres_raw': movie['genres_raw']
            }
            for movie in movies_info_dict
        }
    
    return {
        'user_id': user_id,
        'recommendations': [
            {
                'movie_id': int(movie_id),
                'score': float(score),
                'info': movies_info_key_id[movie_id]
            }
            for movie_id, score in zip(movie_ids, scores)
        ]
    }
