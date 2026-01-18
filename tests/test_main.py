import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy", "authority": "CyberDudeBivash™"}

# Add more tests: register, login, etc.

# © 2026 CyberDudeBivash Pvt. Ltd.