import os
import pytest
from fastapi.testclient import TestClient
from src.main import app, DATA_FILE

client = TestClient(app)

@pytest.fixture(autouse=True)
def setup_and_teardown():
    """Ensure a clean JSON file before and after every test."""
    if os.path.exists(DATA_FILE):
        os.remove(DATA_FILE)
    yield
    if os.path.exists(DATA_FILE):
        os.remove(DATA_FILE)

def test_add_expense():
    payload = {
        "title": "Coffee",
        "amount": 5.50,
        "category": "Food",
        "date": "2026-03-24"
    }
    response = client.post("/expenses", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Coffee"
    assert data["amount"] == 5.50
    assert "id" in data

def test_get_all_expenses():
    client.post("/expenses", json={"title": "A", "amount": 10, "category": "Food", "date": "2026-03-24"})
    client.post("/expenses", json={"title": "B", "amount": 20, "category": "Travel", "date": "2026-03-25"})
    
    response = client.get("/expenses")
    assert response.status_code == 200
    assert len(response.json()) == 2

def test_filter_expenses_by_category():
    client.post("/expenses", json={"title": "A", "amount": 10, "category": "Food", "date": "2026-03-24"})
    client.post("/expenses", json={"title": "B", "amount": 20, "category": "Travel", "date": "2026-03-25"})
    
    response = client.get("/expenses?category=Food")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["category"] == "Food"

def test_calculate_totals():
    client.post("/expenses", json={"title": "A", "amount": 10.0, "category": "Food", "date": "2026-03-24"})
    client.post("/expenses", json={"title": "B", "amount": 15.5, "category": "Food", "date": "2026-03-25"})
    client.post("/expenses", json={"title": "C", "amount": 50.0, "category": "Travel", "date": "2026-03-26"})
    
    overall_response = client.get("/expenses/total")
    assert overall_response.status_code == 200
    assert overall_response.json()["overall_total"] == 75.5
    
    cat_response = client.get("/expenses/total?category=Food")
    assert cat_response.status_code == 200
    assert cat_response.json()["total"] == 25.5

def test_delete_expense():
    add_response = client.post("/expenses", json={"title": "To Delete", "amount": 10, "category": "Misc", "date": "2026-03-24"})
    expense_id = add_response.json()["id"]
    
    del_response = client.delete(f"/expenses/{expense_id}")
    assert del_response.status_code == 200
    
    get_response = client.get("/expenses")
    assert len(get_response.json()) == 0

def test_delete_nonexistent_expense():
    response = client.delete("/expenses/fake-id-123")
    assert response.status_code == 404

