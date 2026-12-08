from fastapi import FastAPI, Query
from fastapi.testclient import TestClient

app = FastAPI()

faux_items = [{"nom": "Item1"}, {"nom": "Item2"}, {"nom": "Item3"}]


@app.get("/items/")
def lire_items(q: str | None = None, skip: int = 0, limit: int = 10):
    return faux_items[skip : skip + limit]


@app.get("/items/{item_id}")
def lire_item(item_id: int, q: str | None = None):
    if q:
        return {"item_id": item_id, "q": q}
    return {"item_id": item_id}


@app.get("/flags")
def flags(court: bool = False):
    return {"court": court}


@app.get("/elements/")
def lire_elements(q: list[str] | None = Query(default=None)):
    return {"q": q}


@app.get("/users/{user_id}/items/{item_id}")
def lire(user_id: int, item_id: str, q: str | None = None, court: bool = False):
    return {"user_id": user_id, "item_id": item_id, "q": q, "court": court}


@app.get("/recherche/")
def recherche(q: str | None = Query(default=None, max_length=50)):
    return {"q": q}


def test_ch04():
    client = TestClient(app)

    assert client.get("/items/?skip=0&limit=2").json() == [
        {"nom": "Item1"},
        {"nom": "Item2"},
    ]
    assert client.get("/items/3?q=salut").json() == {"item_id": 3, "q": "salut"}
    assert client.get("/items/3").json() == {"item_id": 3}

    assert client.get("/flags").json() == {"court": False}
    assert client.get("/flags?court=true").json() == {"court": True}
    assert client.get("/flags?court=1").json() == {"court": True}
    assert client.get("/flags?court=yes").json() == {"court": True}
    assert client.get("/flags?court=off").json() == {"court": False}

    assert client.get("/elements/?q=a&q=b&q=c").json() == {"q": ["a", "b", "c"]}

    r = client.get("/users/1/items/x?q=hi&court=on")
    assert r.json() == {"user_id": 1, "item_id": "x", "q": "hi", "court": True}

    # Query max_length
    assert client.get("/recherche/?q=ok").status_code == 200
    assert client.get("/recherche/?q=" + "a" * 51).status_code == 422

    print("ch04 OK")
