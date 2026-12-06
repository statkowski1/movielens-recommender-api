import pytest

@pytest.mark.asyncio
async def test_health(client):
    response = await client.get('/health')
    assert response.status_code == 200
    assert response.json() == {'status': 'ok'}

@pytest.mark.asyncio
async def test_recommendations(client):
    response = await client.get('/users/1/recommendations?k=5')
    assert response.status_code == 200
    data = response.json()
    assert data['user_id'] == 1
    assert len(data['recommendations']) == 5

@pytest.mark.asyncio
async def test_recommendations_user_not_found(client):
    response = await client.get('/users/999999/recommendations')
    assert response.status_code == 404

@pytest.mark.asyncio
async def test_recommendations_invalid_k(client):
    response = await client.get('/users/1/recommendations?k=-1')
    assert response.status_code == 422

@pytest.mark.asyncio
async def test_movies(client):
    response = await client.get('/movies?genre_name=Comedy&movie_year=2001&limit=5')
    assert response.status_code == 200
    assert len(response.json()) == 5
