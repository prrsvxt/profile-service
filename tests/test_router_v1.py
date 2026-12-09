from uuid import uuid4

import pytest


BASE_URL = '/v1/user-profile'


@pytest.mark.asyncio
async def test_create_user_profile_returns_created_profile(client):
    user_id = uuid4()
    payload = {
        'user_id': str(user_id),
        'display_name': 'Andrew',
        'bio': 'About Andrew',
    }

    response = await client.post(f'{BASE_URL}/', json=payload)

    assert response.status_code == 201
    body = response.json()
    assert body['user_id'] == str(user_id)
    assert body['display_name'] == payload['display_name']
    assert body['bio'] == payload['bio']
    assert body['id']


@pytest.mark.asyncio
async def test_get_user_profile_returns_profile(client):
    user_id = uuid4()
    payload = {
        'user_id': str(user_id),
        'display_name': 'Andrew',
        'bio': None,
    }

    created_response = await client.post(f'{BASE_URL}/', json=payload)
    created_profile = created_response.json()

    response = await client.get(f'{BASE_URL}/{user_id}')

    assert response.status_code == 200
    assert response.json() == created_profile


@pytest.mark.asyncio
async def test_get_missing_user_profile_returns_not_found(client):
    response = await client.get(f'{BASE_URL}/{uuid4()}')

    assert response.status_code == 404
    assert response.json()['error'] == 'ProfileNotFoundError'


@pytest.mark.asyncio
async def test_create_duplicate_user_profile_returns_conflict(client):
    user_id = uuid4()
    payload = {
        'user_id': str(user_id),
        'display_name': 'Andrew',
        'bio': None,
    }

    first_response = await client.post(f'{BASE_URL}/', json=payload)
    second_response = await client.post(f'{BASE_URL}/', json=payload)

    assert first_response.status_code == 201
    assert second_response.status_code == 409
    assert second_response.json()['error'] == 'ProfileAlreadyExistsError'


@pytest.mark.asyncio
async def test_create_user_profile_validates_display_name(client):
    payload = {
        'user_id': str(uuid4()),
        'display_name': '11lfla0#295%',
        'bio': None,
    }

    response = await client.post(f'{BASE_URL}/', json=payload)

    assert response.status_code == 422
