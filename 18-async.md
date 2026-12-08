# Chapitre 18 — Async / await et concurrence

## Projet fil rouge — où en est-on ?

```text
todo_app/
└── app/
    ├── main.py          ← [MODIFIÉ] routes async
    └── database.py      ← [MODIFIÉ — optionnel] version async de la DB
```

> Comportement vérifié par `_checks/test_ch18.py`.

---

## Objectifs

- Comprendre `async def` vs `def` dans FastAPI.
- Savoir quand utiliser l'asynchrone.
- Éviter de bloquer la boucle d'événements.
- Écrire des dépendances et bases de données asynchrones.

---

## 1. FastAPI est asynchrone (ASGI)

FastAPI tourne sur un serveur **ASGI** (Uvicorn). Il gère une **boucle d'événements** (*event loop*) qui peut traiter plusieurs requêtes en parallèle, notamment quand elles attendent des entrées/sorties (réseau, disque, DB).

Deux types de fonctions de route :

**Fichier : `todo_app/app/main.py`**

```python
from fastapi import FastAPI

app = FastAPI()


@app.get("/async")
async def async_route():
    return {"type": "async"}


@app.get("/sync")
def sync_route():
    return {"type": "sync"}
```

**Résultats attendus**

```text
GET /async  -> 200  {"type":"async"}
GET /sync   -> 200  {"type":"sync"}
```

- `async def` : exécutée **dans l'event loop**.
- `def` (sync) : exécutée **dans un threadpool** par FastAPI, pour ne pas bloquer la boucle.

## 2. Le piège du code bloquant

Dans une fonction `async def`, **ne jamais** appeler du code bloquant directement (ex. `time.sleep`, lecture de gros fichier, requête réseau synchrone) : cela **gèle** toute la boucle et donc toutes les requêtes.

```python
import time

# MAUVAIS : bloque l'event loop
@app.get("/mauvais-async")
async def mauvais():
    time.sleep(2)          # bloque toutes les requêtes pendant 2s
    return {"ok": True}
```

Deux solutions :

1. Utiliser une fonction `def` (FastAPI la place dans un threadpool) :
   ```python
   @app.get("/bon-sync")
   def bon_sync():
       time.sleep(2)      # exécuté dans un thread, ne bloque pas la boucle
       return {"ok": True}
   ```
2. Ou utiliser `await` avec une version non bloquante (`asyncio.sleep`, client httpx async, DB async...).

## 3. Déporter du code bloquant : `run_in_threadpool`

Si vous êtes dans une fonction `async` et devez appeler du code bloquant ponctuel, déportez-le dans un thread :

**Fichier : `todo_app/app/main.py`**

```python
from fastapi.concurrency import run_in_threadpool


def blocking_io():
    return "io done"


@app.get("/threadpool")
async def threadpool():
    result = await run_in_threadpool(blocking_io)
    return {"result": result}
```

**Résultat attendu** : `GET /threadpool` → `{"result":"io done"}`.

## 4. Règle de choix

| Situation | Choisir |
|-----------|---------|
| Appels réseau/DB **async** disponibles | `async def` + `await` |
| Bibliothèque **synchrone** (requests, vieux driver...) | `def` (threadpool) |
| Code gourmand en CPU (CPU-bound) | `def` + processus séparé / worker (pas la boucle) |
| Petite logique pure | `def` ou `async def` (peu importe) |

> Le code **CPU-bound** (calculs lourds) ne gagne rien à utiliser `async` : utilisez des workers/processus.

## 5. Dépendances asynchrones

Une dépendance peut être `async` :

**Fichier : `todo_app/app/main.py`**

```python
import asyncio

from fastapi import Depends, FastAPI

app = FastAPI()


async def dep():
    await asyncio.sleep(0)   # opération async (ex. requête DB)
    return "dep"


@app.get("/dep")
async def with_dep(value: str = Depends(dep)):
    return {"value": value}
```

**Résultat attendu** : `GET /dep` → `{"value":"dep"}`.

FastAPI gère les dépendances sync et async de façon transparente.

## 6. Clients HTTP asynchrones

Pour appeler un service externe sans bloquer, utilisez `httpx.AsyncClient` :

```python
import httpx


@app.get("/proxy")
async def proxy():
    async with httpx.AsyncClient() as client:
        r = await client.get("https://example.com")
    return {"status": r.status_code}
```

**Résultat attendu** : `GET /proxy` → `{"status":200}` (si le réseau répond).

## 7. Base de données asynchrone — `database.py` (optionnel)

SQLAlchemy async + driver async (ex. `aiosqlite` pour SQLite, `asyncpg` pour PostgreSQL) :

**Fichier : `todo_app/app/database.py`** (version async)

```python
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

engine = create_async_engine("sqlite+aiosqlite:///./todo_app.db")
AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False)


async def get_db():
    async with AsyncSessionLocal() as session:
        yield session
```

**Fichier : `todo_app/app/routers/items.py`**

```python
from sqlalchemy import select


@app.get("/items/")
async def lister(db=Depends(get_db)):
    result = await db.execute(select(ItemDB))
    return result.scalars().all()
```

**Résultat attendu** : liste des items, sans bloquer l'event loop.

## 8. Tester des routes async

`TestClient` exécute aussi bien les routes sync qu'async ; aucun changement :

**Fichier : `todo_app/tests/test_async.py`**

```python
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)
assert client.get("/async").json() == {"type": "async"}
assert client.get("/threadpool").json() == {"result": "io done"}
```

**Résultat attendu** : les deux assertions passent.

## Vérifier dans Swagger

Tester dans `/docs` :

- `GET /async` : `{"type":"async"}` ;
- `GET /sync` : `{"type":"sync"}` ;
- `GET /dep` : `{"value":"dep"}` ;
- `GET /threadpool` : `{"result":"io done"}`.

## Points clés

- `async def` = event loop ; `def` = threadpool.
- Ne **jamais** bloquer la boucle avec du code synchrone dans `async def`.
- Déportez le bloquant via `run_in_threadpool`, ou utilisez des libs async.
- Le CPU-bound se traite avec des workers/processus, pas `async`.
- Dépendances et DB peuvent être asynchrones.

---

Précédent : [Tests](17-tests.md) | Suivant : [Déploiement](19-deploiement.md)
