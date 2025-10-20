import pytest
import requests

BASE_URL = "http://5.181.109.28:9090/api/v3"

@pytest.fixture(scope="function")
def create_pet():
    payload = {
        "id": 1,
        "name": "Buddy",
        "status": "available"
    }
    responce = requests.post(url=f"{BASE_URL}/pet", json=payload)
    assert responce.status_code == 200
    return responce.json()

@pytest.fixture(scope="function")
def create_order():
    payload = {
        "id": 1,
        "petId": 1,
        "quantity": 1,
        "status": "placed",
        "complete": True
    }
    responce = requests.post(url=f"{BASE_URL}/store/order", json=payload)
    assert responce.status_code == 200
    return responce.json()