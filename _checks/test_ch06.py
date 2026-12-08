from typing import Annotated

from fastapi import FastAPI, Path, Query
from fastapi.testclient import TestClient

app = FastAPI()


@app.get("/items/")
def lire_items(
    q: Annotated[str | None, Query(min_length=3, max_length=50)] = None,
    skip: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 10,
    item_query: Annotated[str | None, Query(alias="item-query", deprecated=True)] = None,
):
    return {"q": q, "skip": skip, "limit": limit, "item_query": item_query}


@app.get("/items/{item_id}")
def lire_item(
    item_id: Annotated[int, Path(title="ID de l'item", ge=1)],
    q: Annotated[str | None, Query(max_length=50)] = None,
):
    resultat = {"item_id": item_id}
    if q:
        resultat["q"] = q
    return resultat


def test_ch06():
    client = TestClient(app)

    r = client.get("/items/?skip=0&limit=10")
    assert r.status_code == 200, r.text
    assert r.json()["limit"] == 10

    # min_length=3 on q
    assert client.get("/items/?q=ab").status_code == 422
    assert client.get("/items/?q=abc").status_code == 200

    # ge=0 on skip
    assert client.get("/items/?skip=-1").status_code == 422

    # le=100 on limit
    assert client.get("/items/?limit=101").status_code == 422

    # alias item-query
    r = client.get("/items/?item-query=hello")
    assert r.json()["item_query"] == "hello"

    # Path ge=1
    assert client.get("/items/0").status_code == 422
    assert client.get("/items/5").json() == {"item_id": 5}

    # OpenAPI contains title for path param and deprecated flag
    schema = client.get("/openapi.json").json()
    item_param = next(
        p for p in schema["paths"]["/items/{item_id}"]["get"]["parameters"]
        if p["name"] == "item_id"
    )
    assert item_param["schema"]["title"] == "ID de l'item"

    print("ch06 OK")
