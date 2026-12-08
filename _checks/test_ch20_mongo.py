import sys
from pathlib import Path

import mongomock
import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "todo_app_mongo"))

from app import database
from app.main import app


@pytest.fixture()
def client():
    database._db = mongomock.MongoClient()["todo_check"]
    with TestClient(app) as test_client:
        yield test_client
    database._db = None


def test_ch20_mongo(client):
    assert client.get("/health").json()["status"] == "ok"

    reponse = client.post(
        "/taches/",
        json={"titre": "Vérifier MongoDB", "priorite": 3},
    )
    assert reponse.status_code == 201, reponse.text
    tache = reponse.json()
    assert tache["titre"] == "Vérifier MongoDB"
    assert tache["terminee"] is False

    assert client.get("/taches/").json()[0]["id"] == tache["id"]
    assert client.get(f"/taches/{tache['id']}").status_code == 200
    assert client.get("/taches/pas-un-id").status_code == 400

    reponse = client.patch(
        f"/taches/{tache['id']}",
        json={"terminee": True, "priorite": 5},
    )
    assert reponse.status_code == 200
    assert reponse.json()["terminee"] is True

    stats = client.get("/taches/stats").json()
    assert stats["total"] == 1
    assert stats["terminees"] == 1
    assert stats["par_priorite"]["5"] == 1

    assert client.delete(f"/taches/{tache['id']}").status_code == 204
    assert client.get(f"/taches/{tache['id']}").status_code == 404

    print("ch20 MongoDB OK")
