from fastapi import Body, FastAPI
from fastapi.testclient import TestClient
from pydantic import BaseModel

app = FastAPI()


class Item(BaseModel):
    nom: str
    description: str | None = None
    prix: float
    taxe: float | None = None


@app.post("/items/")
def creer_item(item: Item):
    item_dict = item.model_dump()
    if item.taxe is not None:
        item_dict["prix_avec_taxe"] = item.prix + item.taxe
    return item_dict


@app.put("/items/{item_id}")
def maj_item(item_id: int, item: Item, q: str | None = None):
    resultat = {"item_id": item_id, **item.model_dump()}
    if q:
        resultat["q"] = q
    return resultat


@app.post("/echelle")
def echelle(importance: int = Body(..., embed=True)):
    return {"importance": importance}


@app.post("/multi")
def multi(item: Item, utilisateur: str = Body(...), importance: int = Body(...)):
    return {"item": item.model_dump(), "utilisateur": utilisateur, "importance": importance}


class Tache(BaseModel):
    titre: str
    description: str | None = None
    faite: bool = False


taches: list[Tache] = []


@app.post("/taches/", status_code=201)
def creer_tache(tache: Tache):
    taches.append(tache)
    return tache


@app.get("/taches/")
def lister_taches():
    return taches


def test_ch05():
    client = TestClient(app)

    payload = {"nom": "Clavier", "description": "Mécanique", "prix": 49.9, "taxe": 5.0}
    r = client.post("/items/", json=payload)
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["nom"] == "Clavier"
    assert abs(body["prix_avec_taxe"] - 54.9) < 1e-9

    # missing required field -> 422
    r = client.post("/items/", json={"description": "x", "prix": 1.0})
    assert r.status_code == 422, r.text

    r = client.put("/items/7", json={"nom": "Souris", "prix": 19.0}, params={"q": "ok"})
    assert r.status_code == 200, r.text
    assert r.json()["item_id"] == 7 and r.json()["q"] == "ok"

    assert client.post("/echelle", json={"importance": 3}).json() == {"importance": 3}

    r = client.post(
        "/multi",
        json={"item": {"nom": "A", "prix": 2.0}, "utilisateur": "bob", "importance": 5},
    )
    assert r.status_code == 200, r.text
    assert r.json()["importance"] == 5

    r = client.post("/taches/", json={"titre": "Apprendre FastAPI"})
    assert r.status_code == 201, r.text
    assert r.json() == {"titre": "Apprendre FastAPI", "description": None, "faite": False}
    assert client.get("/taches/").json()[0]["titre"] == "Apprendre FastAPI"

    print("ch05 OK")
