import json

def test_index_route(client):
    response = client.get('/')
    assert response.status_code == 200
    assert b'Model Evaluation Dashboard' in response.data

def test_get_models(client):
    response = client.get('/api/models')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert isinstance(data, list)
    assert any(m['id'] == 'gpt-4o-mini' for m in data)

def test_evaluate_missing_payload(client):
    response = client.post('/evaluate', json={})
    assert response.status_code == 400
    assert b'Field required' in response.data

def test_evaluate_invalid_model(client):
    payload = {
        "model_id": "test",
        "model_type": "invalid_type",
        "environment_file": "missing.json",
        "eval_type": "alignment"
    }
    response = client.post('/evaluate', json=payload)
    # The route returns 404 if environment file doesn't exist
    assert response.status_code == 404
    assert b'not found' in response.data
