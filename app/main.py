from fastapi import FastAPI
from app.api import health, recommendations, movie, top_movies, movies

app = FastAPI(title='MovieLens Recommender API')
app.include_router(health.router)
app.include_router(recommendations.router)
app.include_router(movie.router)
app.include_router(top_movies.router)
app.include_router(movies.router)
