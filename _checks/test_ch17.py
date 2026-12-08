from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

app = FastAPI()


def get_settings():
    return {"env": "prod"}


@app.get("/env")
def env(settings: dict = Depends(get_settings)):
    return settings


def test_ch17():
    client = TestClient(app)

    # real dependency
    assert client.get("/env").json() == {"env": "prod"}

    # override dependency for tests
    def override_settings():
        return {"env": "test"}

    app.dependency_overrides[get_settings] = override_settings
    try:
        assert client.get("/env").json() == {"env": "test"}
    finally:
        app.dependency_overrides.clear()

    # back to real dependency
    assert client.get("/env").json() == {"env": "prod"}

    print("ch17 OK")
