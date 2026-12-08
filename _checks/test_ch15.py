from fastapi.testclient import TestClient

from _checks.struct_app.main import app


def test_ch15():
    client = TestClient(app)

    assert client.get("/items/").json() == [{"nom": "A"}]
    assert client.get("/items/5").json() == {"item_id": 5}
    assert client.get("/users/").json() == [{"username": "alice"}]

    schema = client.get("/openapi.json").json()
    assert "items" in schema["paths"]["/items/"]["get"]["tags"]
    assert "users" in schema["paths"]["/users/"]["get"]["tags"]

    print("ch15 OK")
