import traceback
from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
try:
    resp = client.get('/api/v1/dashboard/summary', headers={'origin': 'http://127.0.0.1:3000'})
    print('status', resp.status_code)
    print(resp.text)
    print(resp.headers.get('access-control-allow-origin'))
except Exception:
    traceback.print_exc()
