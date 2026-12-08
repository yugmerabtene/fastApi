from fastapi import FastAPI
from fastapi.testclient import TestClient

app = FastAPI()


@app.get("/")
def lire_racine():
    return {"message": "Bonjour le monde"}


@app.get("/items/{item_id}")
def lire_item(item_id: int, q: str | None = None):
    return {"item_id": item_id, "q": q}


def test_ch01():
    client = TestClient(app)

    r = client.get("/")
    assert r.status_code == 200, r.text
    assert r.json() == {"message": "Bonjour le monde"}

    r = client.get("/items/5")
    assert r.status_code == 200, r.text
    assert r.json() == {"item_id": 5, "q": None}

    r = client.get("/items/5?q=test")
    assert r.status_code == 200, r.text
    assert r.json() == {"item_id": 5, "q": "test"}

    print("ch01 OK")
