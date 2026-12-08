from fastapi import FastAPI, status
from fastapi.testclient import TestClient
from pydantic import BaseModel

app = FastAPI()


class UserIn(BaseModel):
    username: str
    password: str
    email: str


class UserOut(BaseModel):
    username: str
    email: str


class Item(BaseModel):
    name: str
    description: str | None = None
    price: float
    tax: float | None = None


@app.post("/user/", response_model=UserOut)
def create_user(user: UserIn):
    return user


@app.post("/users-return/")
def create_user_return(user: UserIn) -> UserOut:
    return user


inventory = {
    "foo": {"name": "Foo", "price": 50.2},
    "bar": {"name": "Bar", "description": "The bartenders", "price": 62, "tax": 20.2},
    "baz": {"name": "Baz", "description": None, "price": 50.2, "tax": 10.5},
}


@app.get("/items/{item_id}/name", response_model=Item, response_model_exclude_unset=True)
def read_item_name(item_id: str):
    return inventory[item_id]


@app.get("/items-list/", response_model=list[Item])
def read_items_list():
    return list(inventory.values())


@app.post("/created/", status_code=status.HTTP_201_CREATED)
def created():
    return {"ok": True}


def test_ch08():
    client = TestClient(app)

    # response_model filters out password
    r = client.post("/user/", json={"username": "bob", "password": "secret", "email": "b@x.com"})
    assert r.status_code == 200, r.text
    assert r.json() == {"username": "bob", "email": "b@x.com"}
    assert "password" not in r.json()

    # return type annotation also filters
    r = client.post(
        "/users-return/", json={"username": "bob", "password": "s", "email": "b@x.com"}
    )
    assert r.json() == {"username": "bob", "email": "b@x.com"}

    # exclude_unset: foo has only name & price
    r = client.get("/items/foo/name")
    assert r.json() == {"name": "Foo", "price": 50.2}

    # list response model
    r = client.get("/items-list/")
    assert isinstance(r.json(), list) and len(r.json()) == 3

    # status code
    assert client.post("/created/").status_code == 201

    # OpenAPI: password absent from UserOut schema
    schema = client.get("/openapi.json").json()
    assert "password" not in schema["components"]["schemas"]["UserOut"]["properties"]

    print("ch08 OK")
