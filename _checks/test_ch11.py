from typing import Annotated

from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.testclient import TestClient

app = FastAPI()


def verif_token(x_token: Annotated[str | None, Header()] = None):
    if x_token != "secret":
        raise HTTPException(status_code=400, detail="X-Token invalide")
    return x_token


def get_query(q: str | None = None):
    return q or "defaut"


class CommonParams:
    def __init__(self, skip: int = 0, limit: int = 10):
        self.skip = skip
        self.limit = limit


async def get_db():
    db = {"open": True}
    try:
        yield db
    finally:
        db["open"] = False


def gestionnaire(q: Annotated[str, Depends(get_query)]):
    return q


@app.get("/items/")
def read_items(commons: Annotated[CommonParams, Depends()]):
    return {"skip": commons.skip, "limit": commons.limit}


@app.get("/db/")
def use_db(db: Annotated[dict, Depends(get_db)]):
    return {"open": db["open"]}


@app.get("/secure/")
def secure(token: Annotated[str, Depends(verif_token)]):
    return {"token": token}


@app.get("/sub/")
def sub(q: Annotated[str, Depends(gestionnaire)]):
    return {"q": q}


def test_ch11():
    client = TestClient(app)

    r = client.get("/items/?skip=5&limit=20")
    assert r.json() == {"skip": 5, "limit": 20}

    r = client.get("/db/")
    assert r.json() == {"open": True}

    # missing/incorrect token
    assert client.get("/secure/").status_code == 400
    assert client.get("/secure/", headers={"x-token": "bad"}).status_code == 400
    r = client.get("/secure/", headers={"x-token": "secret"})
    assert r.status_code == 200
    assert r.json() == {"token": "secret"}

    # sub-dependency
    assert client.get("/sub/").json() == {"q": "defaut"}
    assert client.get("/sub/?q=abc").json() == {"q": "abc"}

    print("ch11 OK")
