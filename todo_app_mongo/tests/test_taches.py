"""Tests de l'API Todo MongoDB.

Les tests utilisent mongomock pour remplacer MongoDB : ils ne nécessitent donc
aucun serveur et ne touchent pas aux données réelles.
"""

import sys
from pathlib import Path

import mongomock
import pytest
from fastapi.testclient import TestClient

# Permet d'importer le package "app" quand pytest est lancé depuis ce dossier.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import database
from app.main import app


@pytest.fixture()
def client():
    """Fournit un client HTTP avec une base MongoDB simulée et vide."""
    database._db = mongomock.MongoClient()["todo_test"]
    with TestClient(app) as test_client:
        yield test_client
    # On oublie la base de test pour que le test suivant reparte de zéro.
    database._db = None


def test_sante(client):
    """La route /health doit répondre quand la base est joignable."""
    reponse = client.get("/health")
    assert reponse.status_code == 200
    assert reponse.json() == {"status": "ok", "base": "todo_test"}


def test_creation_et_lecture(client):
    """Une tâche créée doit être relue avec les mêmes valeurs."""
    assert client.get("/taches/").json() == []

    reponse = client.post(
        "/taches/",
        json={
            "titre": "Apprendre MongoDB",
            "description": "CRUD avec PyMongo",
            "priorite": 3,
        },
    )
    assert reponse.status_code == 201, reponse.text
    tache = reponse.json()
    assert tache["titre"] == "Apprendre MongoDB"
    assert tache["terminee"] is False
    assert tache["priorite"] == 3
    assert isinstance(tache["id"], str)

    reponse = client.get(f"/taches/{tache['id']}")
    assert reponse.status_code == 200
    assert reponse.json()["id"] == tache["id"]


def test_validation(client):
    """Les valeurs hors limites doivent être refusées avec un code 422."""
    assert client.post("/taches/", json={"titre": ""}).status_code == 422
    assert client.post("/taches/", json={"titre": "x", "priorite": 9}).status_code == 422


def test_modification(client):
    """Un PATCH ne modifie que les champs fournis."""
    tache = client.post("/taches/", json={"titre": "À faire"}).json()

    reponse = client.patch(
        f"/taches/{tache['id']}",
        json={"terminee": True, "priorite": 5},
    )
    assert reponse.status_code == 200
    modifiee = reponse.json()
    assert modifiee["terminee"] is True
    assert modifiee["priorite"] == 5

    # Un corps vide est refusé, et un null explicite aussi.
    assert client.patch(f"/taches/{tache['id']}", json={}).status_code == 400
    assert client.patch(f"/taches/{tache['id']}", json={"titre": None}).status_code == 422


def test_filtres_et_stats(client):
    """Les filtres, la recherche, la pagination et les stats sont cohérents."""
    client.post("/taches/", json={"titre": "Acheter du café", "priorite": 2})
    tache = client.post("/taches/", json={"titre": "Finir le projet", "priorite": 5})
    client.patch(f"/taches/{tache.json()['id']}", json={"terminee": True})

    assert len(client.get("/taches/").json()) == 2
    assert len(client.get("/taches/?terminee=true").json()) == 1
    assert len(client.get("/taches/?priorite_min=5").json()) == 1
    assert len(client.get("/taches/?q=café").json()) == 1
    assert len(client.get("/taches/?skip=0&limit=1").json()) == 1

    stats = client.get("/taches/stats").json()
    assert stats["total"] == 2
    assert stats["terminees"] == 1
    assert stats["en_cours"] == 1
    assert stats["par_priorite"]["5"] == 1


def test_suppression(client):
    """Une tâche supprimée ne doit plus être accessible."""
    tache = client.post("/taches/", json={"titre": "Temporaire"}).json()

    assert client.delete(f"/taches/{tache['id']}").status_code == 204
    assert client.get(f"/taches/{tache['id']}").status_code == 404
    assert client.delete(f"/taches/{tache['id']}").status_code == 404


def test_identifiant_invalide(client):
    """Un ObjectId mal formé donne 400 ; un identifiant valide mais absent, 404."""
    assert client.get("/taches/pas-un-id").status_code == 400
    assert client.get("/taches/000000000000000000000000").status_code == 404
