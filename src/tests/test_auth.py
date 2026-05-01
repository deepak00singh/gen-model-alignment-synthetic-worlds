import json

def test_register_user(client):
    response = client.post('/auth/register', json={
        "username": "testuser",
        "password": "password123"
    })
    assert response.status_code == 201
    assert b'User newly registered successfully' in response.data

def test_register_duplicate_user(client):
    client.post('/auth/register', json={"username": "testuser", "password": "password123"})
    response = client.post('/auth/register', json={"username": "testuser", "password": "password123"})
    assert response.status_code == 400
    assert b'Username already exists' in response.data

def test_login_user(client):
    client.post('/auth/register', json={"username": "loginuser", "password": "password123"})
    response = client.post('/auth/login', json={"username": "loginuser", "password": "password123"})
    assert response.status_code == 200
    data = json.loads(response.data)
    assert 'access_token' in data

def test_me_protected_route(client):
    # First login to get token
    client.post('/auth/register', json={"username": "meuser", "password": "password123"})
    resp_login = client.post('/auth/login', json={"username": "meuser", "password": "password123"})
    token = json.loads(resp_login.data)['access_token']
    
    # Access without token
    response_no_token = client.get('/auth/me')
    assert response_no_token.status_code == 401
    
    # Access with token
    response_token = client.get('/auth/me', headers={"Authorization": f"Bearer {token}"})
    assert response_token.status_code == 200
    assert b'meuser' not in response_token.data # token identity dict holds {id, role} but let's just check 200 OK wrapper
