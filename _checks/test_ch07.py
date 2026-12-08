from typing import Annotated

from fastapi import Body, FastAPI
from fastapi.testclient import TestClient
from pydantic import BaseModel, Field

app = FastAPI()


class Image(BaseModel):
    url: str
    nom: str


class Item(BaseModel):
    nom: str
    description: str | None = Field(default=None, max_length=300)
    prix: float = Field(gt=0, description="Le prix doit être supérieur à zéro")
    taxe: float | None = None
    tags: set[str] = set()
    image: Image | None = None


class Offre(BaseModel):
    nom: str
    description: str | None = None
    items: list[Item]


@app.put("/items/{item_id}")
def maj_item(item_id: int, item: Item):
    return {"item_id": item_id, **item.model_dump()}


@app.post("/offres/")
def creer_offre(offre: Offre):
    return offre


@app.post("/images/multiple/")
def creer_images(images: list[Image]):
    return images


@app.put("/items-embed/{item_id}")
def maj_item_embed(item_id: int, item: Annotated[Item, Body(embed=True)]):
    return {"item_id": item_id, **item.model_dump()}


def test_ch07():
    client = TestClient(app)

    # nested model + set + Field(gt=0)
    payload = {
        "nom": "Clavier",
        "prix": 49.9,
        "tags": ["a", "b", "a"],
        "image": {"url": "http://x/y.png", "nom": "clavier.png"},
    }
    r = client.put("/items/9", json=payload)
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["item_id"] == 9
    assert sorted(body["tags"]) == ["a", "b"]
    assert body["image"]["nom"] == "clavier.png"

    # Field(gt=0)
    assert client.put("/items/9", json={"nom": "X", "prix": 0}).status_code == 422

    # description max_length
    long_desc = {**payload, "description": "a" * 301}
    assert client.put("/items/9", json=long_desc).status_code == 422

    # nested list model
    offre = {
        "nom": "Pack",
        "items": [{"nom": "A", "prix": 1.0}, {"nom": "B", "prix": 2.0}],
    }
    r = client.post("/offres/", json=offre)
    assert r.status_code == 200, r.text
    assert len(r.json()["items"]) == 2

    # body of list
    r = client.post("/images/multiple/", json=[{"url": "u", "nom": "n"}])
    assert r.status_code == 200, r.text
    assert r.json() == [{"url": "u", "nom": "n"}]

    # embed
    r = client.put("/items-embed/3", json={"item": {"nom": "Souris", "prix": 5.0}})
    assert r.status_code == 200, r.text
    assert r.json()["nom"] == "Souris"

    print("ch07 OK")
