from fastapi.testclient import TestClient

from _checks.todo_sql.main import app


def test_ch14_files():
    client = TestClient(app)

    r = client.post("/items/", json={"nom": "Clavier", "prix": 49.9})
    assert r.status_code == 201, r.text
    assert r.json() == {"id": 1, "nom": "Clavier", "prix": 49.9}

    r = client.get("/items/")
    assert r.json() == [{"id": 1, "nom": "Clavier", "prix": 49.9}]

    assert client.get("/items/999").status_code == 404

    print("ch14 (multi-fichiers) OK")
