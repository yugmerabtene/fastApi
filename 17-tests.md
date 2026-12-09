# Chapitre 17 — Tests

## Projet fil rouge — où en est-on ?

On ajoute un dossier de tests :

```text
todo_app/
├── app/
│   └── main.py
└── tests/
    ├── conftest.py       ← [NOUVEAU] fixtures partagées
    └── test_api.py       ← [NOUVEAU] tests de l'API
```

> Ce chapitre est lui-même vérifié par `_checks/test_ch17.py` (pattern `dependency_overrides`, `TestClient`).

Dependencies (souvent déjà présentes) :

```bash
pip install pytest httpx
```

---

## Objectifs

- Tester une API FastAPI avec `TestClient` et `pytest`.
- Comprendre `dependency_overrides`.
- Structurer des tests fiables (base de données de test, isolation).

---

## 1. Un premier test

**Fichier : `todo_app/tests/test_api.py`** (nouveau)

```python
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_root():
    response = client.get("/")
    assert response.status_code == 200
```

**Résultat attendu** (depuis `todo_app/`) :

```bash
pytest -q
# .                                                                        [100%]
# 1 passed
```

`TestClient` (fourni par FastAPI) simule un client HTTP **sans lancer de serveur**.

## 2. Tester POST / validation

**Fichier : `todo_app/tests/test_api.py`**

```python
def test_create_item():
    response = client.post(
        "/items/",
        json={"nom": "Clavier", "prix": 49.9},
    )
    assert response.status_code == 201
    assert response.json()["nom"] == "Clavier"


def test_create_item_invalid():
    response = client.post("/items/", json={"nom": "X"})  # prix manquant
    assert response.status_code == 422
```

**Résultat attendu** : `2 passed`.

## 3. Tester l'authentification

**Fichier : `todo_app/tests/test_api.py`**

```python
def test_protected_without_token():
    assert client.get("/users/me").status_code == 401


def test_login_and_me():
    r = client.post("/token", data={"username": "alice", "password": "wonderland"})
    token = r.json()["access_token"]
    r = client.get("/users/me", headers={"Authorization": f"Bearer {token}"})
    assert r.json() == {"username": "alice"}
```

**Résultat attendu** : les deux tests passent.

## 4. `dependency_overrides` : isoler les dependencies

On remplace une dependency réelle (ex. session de base de données, service externe) par une version de test :

**Fichier : `todo_app/tests/test_api.py`**

```python
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

app = FastAPI()


def get_settings():
    return {"env": "prod"}


@app.get("/env")
def env(settings: dict = Depends(get_settings)):
    return settings


client = TestClient(app)


def test_override():
    def override_settings():
        return {"env": "test"}

    app.dependency_overrides[get_settings] = override_settings
    try:
        assert client.get("/env").json() == {"env": "test"}
    finally:
        app.dependency_overrides.clear()
```

**Résultat attendu** : `test_override` passe ; après `clear()`, la dependency réelle est rétablie.

C'est la technique recommandée pour injecter une **base de données de test** à la place de la base réelle.

## 5. Base de données de test

Utilisez une base séparée (SQLite en mémoire) et remplacez `get_db` par une version de test :

**Fichier : `todo_app/tests/conftest.py`**

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import get_db
from app.main import app
from app.models import Base

engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

Base.metadata.create_all(bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
```

**Résultat attendu** : les tests utilisent une base de données en mémoire, la base réelle n'est jamais touchée.

## 6. Structures et fixtures pytest

**Fichier : `todo_app/tests/conftest.py`** (fixture client)

```python
import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture()
def client():
    with TestClient(app) as c:   # déclenche lifespan
        yield c
```

**Fichier : `todo_app/tests/test_api.py`**

```python
def test_root(client):
    assert client.get("/").status_code == 200
```

**Résultat attendu** : `test_root` passe et reçoit le client via la fixture.

- `conftest.py` centralise fixtures et configuration.
- La fixture `with TestClient(app)` déclenche le `lifespan`.
- Isolez les tests : base remise à zéro, pas d'état partagé modifiable.

## 7. Bonnes pratiques

- Tester les cas **nominaux** et les cas **d'erreur** (401, 404, 422).
- Faire de l'override sur les dependencies externes (base de données, courriel, services).
- Vérifier le **schéma OpenAPI** si l'API est publique.
- Garder les tests rapides et indépendants.

## Vérifier dans Swagger

`GET /env` renvoie `{"env":"prod"}` dans Swagger, car la vraie dependency est
utilisée.

Les tests, eux, remplacent la dependency par `override_settings` et obtiennent
`{"env":"test"}`. Swagger ne montre donc pas les substitutions réservées aux
tests.

## Points clés

- `TestClient` permet de tester sans serveur HTTP réel.
- `pytest` organise et exécute les tests.
- `app.dependency_overrides[...]` remplace une dependency (base de données, configuration...).
- Une base de données de test en mémoire (`StaticPool`) isole les tests.
- Les fixtures pytest centralisent l'initialisation.

---

Précédent : [Background tasks et lifespan](16-taches-arriere-plan-et-lifespan.md) | Suivant : [Async / await](18-async.md)
