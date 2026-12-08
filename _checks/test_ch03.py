from enum import Enum

from fastapi import FastAPI
from fastapi.testclient import TestClient

app = FastAPI()


@app.get("/items/{item_id}")
def lire_item(item_id: int):
    return {"item_id": item_id}


@app.get("/users/me")
def lire_moi():
    return {"user": "moi"}


@app.get("/users/{user_id}")
def lire_user(user_id: str):
    return {"user_id": user_id}


class ModeleNom(str, Enum):
    alexnet = "alexnet"
    resnet = "resnet"
    lenet = "lenet"


@app.get("/modeles/{nom_modele}")
def lire_modele(nom_modele: ModeleNom):
    if nom_modele is ModeleNom.alexnet:
        return {"nom_modele": nom_modele, "message": "Bon choix !"}
    return {"nom_modele": nom_modele}


@app.get("/fichiers/{chemin:path}")
def lire_fichier(chemin: str):
    return {"chemin": chemin}


def test_ch03():
    client = TestClient(app)

    # typed path param
    assert client.get("/items/42").json() == {"item_id": 42}
    assert client.get("/items/foo").status_code == 422

    # route ordering: /users/me must win over /users/{user_id}
    assert client.get("/users/me").json() == {"user": "moi"}

    # enum
    assert client.get("/modeles/alexnet").json()["message"] == "Bon choix !"
    assert client.get("/modeles/resnet").json() == {"nom_modele": "resnet"}
    assert client.get("/modeles/vgg").status_code == 422

    # :path converter
    assert client.get("/fichiers/a/b/c.txt").json() == {"chemin": "a/b/c.txt"}

    print("ch03 OK")
