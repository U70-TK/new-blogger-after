import os
import pytest
from fastapi.testclient import TestClient

import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.main import app


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


def test_health(client):
    r = client.get('/health')
    assert r.status_code == 200


def test_register_and_login(client):
    r = client.post('/auth/register', json={"username": "tester", "password": "pass123"})
    assert r.status_code == 200
    r2 = client.post('/auth/login_json', json={"username": "tester", "password": "pass123"})
    assert r2.status_code == 200
    token = r2.json().get('access_token')
    assert token


def test_create_post_and_feed(client):
    r2 = client.post('/auth/login_json', json={"username": "tester", "password": "pass123"})
    token = r2.json().get('access_token')
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    r = client.post('/posts/', json={"content": "Hello world"}, headers=headers)
    assert r.status_code == 200
    feed = client.get('/posts/')
    assert feed.status_code == 200
    assert len(feed.json()) >= 1


def test_user_profile(client):
    r = client.get('/users/tester')
    assert r.status_code == 200
    body = r.json()
    assert body.get('username') == 'tester'
    assert 'posts' in body
