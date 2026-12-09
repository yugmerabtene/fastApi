# Chapitre 18 — Async / await et concurrence

## Projet fil rouge — où en est-on ?

```text
todo_app/
└── app/
    ├── main.py          ← [MODIFIÉ] routes asynchrones
    └── database.py      ← [MODIFIÉ — optionnel] version asynchrone de la base
```

> Comportement vérifié par `_checks/test_ch18.py`.

---

## Objectifs

- Comprendre la différence entre `async def` et `def` dans FastAPI.
- Savoir quand utiliser l'asynchrone.
- Éviter de bloquer la boucle d'événements.
- Écrire des dependencies et bases de données asynchrones.

---

## 1. FastAPI est asynchrone (ASGI)

FastAPI tourne sur un serveur **ASGI** (Uvicorn). Il gère une **boucle d'événements** (*event loop*) qui peut traiter plusieurs requêtes en parallèle, notamment lorsqu'elles attendent des entrées/sorties (réseau, disque, base de données).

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

- `async def` : la fonction s'exécute **dans la boucle d'événements**.
- `def` (fonction synchrone) : FastAPI l'exécute **dans un pool de threads** (*threadpool*), pour ne pas bloquer la boucle.

## 2. Le piège du code bloquant

Dans une fonction `async def`, **ne jamais** appeler du code bloquant directement (ex. `time.sleep`, lecture de gros fichier, requête réseau synchrone) : cela **bloque** toute la boucle, et donc toutes les requêtes.

```python
import time

# MAUVAIS : bloque la boucle d'événements
@app.get("/mauvais-async")
async def mauvais():
    time.sleep(2)          # bloque toutes les requêtes pendant 2s
    return {"ok": True}
```

Deux solutions :

1. Utiliser une fonction `def` : FastAPI l'exécute dans un pool de threads.
   ```python
   @app.get("/bon-sync")
   def bon_sync():
       time.sleep(2)      # exécuté dans un thread séparé, sans bloquer la boucle
       return {"ok": True}
   ```
2. Ou utiliser `await` avec une version non bloquante (`asyncio.sleep`, un client httpx asynchrone, une base de données asynchrone, etc.).

## 3. Exécuter du code bloquant dans un thread séparé : `run_in_threadpool`

Si vous êtes dans une fonction `async` et devez appeler ponctuellement du code bloquant, exécutez-le dans un thread séparé :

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
| Appels réseau ou base de données **asynchrones** disponibles | `async def` + `await` |
| Bibliothèque **synchrone** (requests, ancien pilote...) | `def` (pool de threads) |
| Code gourmand en CPU (*CPU-bound*) | `def` + processus séparé ou processus de travail (pas la boucle) |
| Petite logique pure | `def` ou `async def` (peu importe) |

> Le code **gourmand en CPU** (calculs lourds) ne gagne rien à utiliser `async` : utilisez des processus de travail.

## 5. Dependencies asynchrones

Une dependency peut être asynchrone :

**Fichier : `todo_app/app/main.py`**

```python
import asyncio

from fastapi import Depends, FastAPI

app = FastAPI()


async def dep():
    await asyncio.sleep(0)   # opération asynchrone (ex. requête à la base de données)
    return "dep"


@app.get("/dep")
async def with_dep(value: str = Depends(dep)):
    return {"value": value}
```

**Résultat attendu** : `GET /dep` → `{"value":"dep"}`.

FastAPI gère de façon transparente les dependencies synchrones comme les dependencies asynchrones.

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

SQLAlchemy asynchrone avec un pilote asynchrone (ex. `aiosqlite` pour SQLite, `asyncpg` pour PostgreSQL) :

**Fichier : `todo_app/app/database.py`** (version asynchrone)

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

**Résultat attendu** : liste des items, sans bloquer la boucle d'événements.

## 8. Tester des routes asynchrones

`TestClient` exécute aussi bien les routes synchrones qu'asynchrones ; aucun changement :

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

- `async def` s'exécute dans la boucle d'événements ; `def` dans un pool de threads.
- Ne **jamais** bloquer la boucle avec du code synchrone dans une fonction `async def`.
- Pour du code bloquant, utilisez `run_in_threadpool` ou une bibliothèque asynchrone.
- Le code gourmand en CPU se traite avec des processus de travail, et non avec `async`.
- Les dependencies et la base de données peuvent être asynchrones.

---

Précédent : [Tests](17-tests.md) | Suivant : [Déploiement](19-deploiement.md)
