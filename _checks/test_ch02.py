from fastapi import FastAPI
from fastapi.testclient import TestClient

app = FastAPI()


@app.get("/")
def lire_racine():
    return {"message": "Bonjour le monde"}


@app.get("/liste")
def lire_liste():
    return ["a", "b", "c"]


@app.get("/nombre")
def lire_nombre():
    return 42


def test_ch02():
    client = TestClient(app)

    assert client.get("/").json() == {"message": "Bonjour le monde"}
    assert client.get("/liste").json() == ["a", "b", "c"]
    r = client.get("/nombre")
    assert r.json() == 42
    # OpenAPI schema present
    r = client.get("/openapi.json")
    assert r.status_code == 200
    assert "/liste" in r.json()["paths"]

    print("ch02 OK")
