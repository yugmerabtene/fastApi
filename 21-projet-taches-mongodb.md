# Chapitre 21 — Projet : API de tâches avec MongoDB

## Objectif

Assembler une API complète de gestion de tâches avec FastAPI et MongoDB :

- créer, lire, modifier et supprimer des tâches ;
- filtrer par état, priorité et recherche textuelle ;
- paginer les résultats ;
- calculer des statistiques ;
- vérifier chaque route dans Swagger ;
- tester l'API sans serveur MongoDB grâce à `mongomock`.

Le code complet et commenté se trouve dans le dossier
[`todo_app_mongo/`](todo_app_mongo/).

## 1. Différence avec la variante SQL

Le chapitre 14 a montré une persistance SQL avec SQLAlchemy. Cette variante
MongoDB conserve la même API REST mais change la couche de stockage :

| SQL | MongoDB |
|-----|---------|
| `database.py` avec `SessionLocal` | `database.py` avec `MongoClient` |
| modèles ORM | documents BSON |
| schémas Pydantic | schémas Pydantic |
| `select`, `get`, `delete` | `find`, `find_one`, `update_one`, `delete_one` |

Le dossier est séparé pour que les deux exemples coexistent.

## 2. Structure

```text
todo_app_mongo/
├── app/
│   ├── __init__.py
│   ├── database.py
│   ├── schemas.py
│   ├── main.py
│   └── routers/
│       ├── __init__.py
│       └── taches.py
├── tests/
│   └── test_taches.py
├── docker-compose.yml
├── requirements.txt
└── .env.example
```

## 3. Installation

```bash
cd todo_app_mongo
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Sous Windows :

```bat
cd todo_app_mongo
py -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r requirements.txt
```

Démarrer MongoDB :

```bash
docker compose up -d
```

Ou utiliser un service MongoDB local, ou un cluster Atlas.

Variables d'environnement :

```bash
export MONGO_URL="mongodb://localhost:27017"
export MONGO_DB="todo_app"
```

Sous Windows PowerShell :

```powershell
$env:MONGO_URL = "mongodb://localhost:27017"
$env:MONGO_DB = "todo_app"
```

Les valeurs par défaut fonctionnent sans variables si MongoDB écoute sur
`localhost:27017`.

## 4. `app/database.py`

```python
import os

from pymongo import MongoClient

MONGO_URL = os.getenv("MONGO_URL", "mongodb://localhost:27017")
MONGO_DB = os.getenv("MONGO_DB", "todo_app")

_client = None
_db = None


def get_client():
    global _client
    if _client is None:
        _client = MongoClient(MONGO_URL, serverSelectionTimeoutMS=5000)
    return _client


def get_db():
    global _db
    if _db is None:
        _db = get_client()[MONGO_DB]
    return _db


def create_indexes(db):
    db["taches"].create_index("creee_le")
    db["taches"].create_index([("terminee", 1), ("priorite", -1)])
```

Points importants :

- le client est créé une seule fois ;
- `get_db` est une dépendance FastAPI ;
- `_db` peut être remplacé dans les tests par une base `mongomock` ;
- les index sont créés au démarrage.

## 5. `app/schemas.py`

```python
from datetime import datetime

from pydantic import BaseModel, Field, field_validator


class TacheCreate(BaseModel):
    titre: str = Field(min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=1000)
    terminee: bool = False
    priorite: int = Field(default=1, ge=1, le=5)


class TacheUpdate(BaseModel):
    titre: str | None = Field(default=None, min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=1000)
    terminee: bool | None = None
    priorite: int | None = Field(default=None, ge=1, le=5)

    @field_validator("titre", "terminee", "priorite")
    @classmethod
    def refuser_none(cls, valeur):
        if valeur is None:
            raise ValueError("valeur nulle interdite")
        return valeur


class TacheRead(BaseModel):
    id: str
    titre: str
    description: str | None
    terminee: bool
    priorite: int
    creee_le: datetime
    maj_le: datetime


class TacheStats(BaseModel):
    total: int
    terminees: int
    en_cours: int
    par_priorite: dict[str, int]
```

`TacheUpdate` utilise des champs optionnels : seuls les champs envoyés sont
modifiés.

## 6. `app/routers/taches.py`

```python
import re
from datetime import datetime, timezone
from typing import Any

from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException, Query
from pymongo import ReturnDocument
from pymongo.database import Database

from ..database import get_db
from ..schemas import TacheCreate, TacheRead, TacheStats, TacheUpdate

router = APIRouter(prefix="/taches", tags=["taches"])


def tache_depuis_document(document: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": str(document["_id"]),
        "titre": document["titre"],
        "description": document.get("description"),
        "terminee": document["terminee"],
        "priorite": document["priorite"],
        "creee_le": document["creee_le"],
        "maj_le": document["maj_le"],
    }


def identifiant(tache_id: str) -> ObjectId:
    if not ObjectId.is_valid(tache_id):
        raise HTTPException(status_code=400, detail="identifiant invalide")
    return ObjectId(tache_id)
```

### Création

```python
@router.post("/", response_model=TacheRead, status_code=201)
def creer_tache(tache: TacheCreate, db: Database = Depends(get_db)):
    maintenant = datetime.now(timezone.utc)
    document = tache.model_dump()
    document["creee_le"] = maintenant
    document["maj_le"] = maintenant
    resultat = db["taches"].insert_one(document)
    document["_id"] = resultat.inserted_id
    return tache_depuis_document(document)
```

### Statistiques

```python
@router.get("/stats", response_model=TacheStats)
def statistiques(db: Database = Depends(get_db)):
    collection = db["taches"]
    total = collection.count_documents({})
    terminees = collection.count_documents({"terminee": True})
    return {
        "total": total,
        "terminees": terminees,
        "en_cours": total - terminees,
        "par_priorite": {
            str(priorite): collection.count_documents({"priorite": priorite})
            for priorite in range(1, 6)
        },
    }
```

La route `/stats` est déclarée **avant** `/{tache_id}` pour ne pas être
interprétée comme un identifiant.

### Liste, filtres et pagination

```python
@router.get("/", response_model=list[TacheRead])
def lister_taches(
    terminee: bool | None = None,
    priorite_min: int | None = Query(default=None, ge=1, le=5),
    q: str | None = Query(default=None, min_length=1, max_length=100),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    db: Database = Depends(get_db),
):
    filtre: dict[str, Any] = {}
    if terminee is not None:
        filtre["terminee"] = terminee
    if priorite_min is not None:
        filtre["priorite"] = {"$gte": priorite_min}
    if q:
        motif = re.escape(q)
        filtre["$or"] = [
            {"titre": {"$regex": motif, "$options": "i"}},
            {"description": {"$regex": motif, "$options": "i"}},
        ]

    curseur = (
        db["taches"]
        .find(filtre)
        .sort("creee_le", -1)
        .skip(skip)
        .limit(limit)
    )
    return [tache_depuis_document(document) for document in curseur]
```

### Lecture, modification, suppression

```python
@router.get("/{tache_id}", response_model=TacheRead)
def lire_tache(tache_id: str, db: Database = Depends(get_db)):
    document = db["taches"].find_one({"_id": identifiant(tache_id)})
    if document is None:
        raise HTTPException(status_code=404, detail="tâche introuvable")
    return tache_depuis_document(document)


@router.patch("/{tache_id}", response_model=TacheRead)
def modifier_tache(
    tache_id: str,
    data: TacheUpdate,
    db: Database = Depends(get_db),
):
    modifications = data.model_dump(exclude_unset=True)
    if not modifications:
        raise HTTPException(status_code=400, detail="aucune modification")
    modifications["maj_le"] = datetime.now(timezone.utc)

    document = db["taches"].find_one_and_update(
        {"_id": identifiant(tache_id)},
        {"$set": modifications},
        return_document=ReturnDocument.AFTER,
    )
    if document is None:
        raise HTTPException(status_code=404, detail="tâche introuvable")
    return tache_depuis_document(document)


@router.delete("/{tache_id}", status_code=204)
def supprimer_tache(tache_id: str, db: Database = Depends(get_db)):
    resultat = db["taches"].delete_one({"_id": identifiant(tache_id)})
    if resultat.deleted_count == 0:
        raise HTTPException(status_code=404, detail="tâche introuvable")
    return None
```

## 7. `app/main.py`

```python
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException
from pymongo.database import Database

from .database import create_indexes, get_db
from .routers import taches


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_indexes(get_db())
    yield


app = FastAPI(
    title="Todo API MongoDB",
    description="API de tâches avec FastAPI et MongoDB",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(taches.router)


@app.get("/")
def racine():
    return {"message": "Todo API MongoDB"}


@app.get("/health")
def sante(db: Database = Depends(get_db)):
    try:
        db.list_collection_names()
    except Exception as erreur:
        raise HTTPException(
            status_code=503, detail="MongoDB indisponible"
        ) from erreur
    return {"status": "ok", "base": db.name}
```

## 8. Lancer l'application

```bash
cd todo_app_mongo
uvicorn app.main:app --reload
```

Sortie attendue :

```text
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Application startup complete.
```

Ouvrir <http://127.0.0.1:8000/docs>.

## 9. Vérifier dans Swagger

### Créer

Déplier `POST /taches/`, cliquer sur **Try it out**, saisir :

```json
{
  "titre": "Apprendre MongoDB",
  "description": "CRUD avec PyMongo",
  "priorite": 3
}
```

Cliquer sur **Execute**. Résultat attendu :

```text
201
{
  "id": "65f1c2a9b3d4e5f6a7b8c9d0",
  "titre": "Apprendre MongoDB",
  "description": "CRUD avec PyMongo",
  "terminee": false,
  "priorite": 3,
  "creee_le": "2026-01-15T10:30:00Z",
  "maj_le": "2026-01-15T10:30:00Z"
}
```

L'identifiant réel sera différent. Copiez-le pour les appels suivants.

### Lister

`GET /taches/` puis **Execute** :

```text
200
[
  {
    "id": "65f1c2a9b3d4e5f6a7b8c9d0",
    "titre": "Apprendre MongoDB",
    ...
  }
]
```

### Filtrer

Tester :

```text
GET /taches/?terminee=false
GET /taches/?priorite_min=3
GET /taches/?q=mongo
GET /taches/?skip=0&limit=10
```

Chaque filtre se combine avec les autres.

### Lire une tâche

`GET /taches/{tache_id}`, coller l'identifiant, **Execute** : `200` avec le
document.

Un identifiant mal formé renvoie `400` ; un identifiant valide mais absent
renvoie `404`.

### Modifier

`PATCH /taches/{tache_id}` avec :

```json
{"terminee": true, "priorite": 5}
```

Résultat attendu : `200`, `terminee` passe à `true`.

Un corps vide renvoie `400`.

### Statistiques

`GET /taches/stats` :

```text
200
{
  "total": 1,
  "terminees": 1,
  "en_cours": 0,
  "par_priorite": {"1": 0, "2": 0, "3": 0, "4": 0, "5": 1}
}
```

### Supprimer

`DELETE /taches/{tache_id}` : `204`, sans corps.

Un second appel renvoie `404`.

### Santé

`GET /health` :

```text
200
{"status": "ok", "base": "todo_app"}
```

## 10. Tests sans MongoDB

Le fichier `tests/test_taches.py` remplace la base par `mongomock` :

```python
import mongomock
import pytest
from fastapi.testclient import TestClient

from app import database
from app.main import app


@pytest.fixture()
def client():
    database._db = mongomock.MongoClient()["todo_test"]
    with TestClient(app) as test_client:
        yield test_client
    database._db = None
```

Lancer :

```bash
cd todo_app_mongo
python -m pytest tests -q
```

Résultat attendu :

```text
7 passed
```

Les tests couvrent la création, la validation, la lecture, la modification, les
filtres, les statistiques, la suppression et les identifiants invalides.

## 11. Passer en production

- Utiliser MongoDB Atlas ou un replica set.
- Activer l'authentification MongoDB.
- Ne pas exposer le port `27017` publiquement.
- Stocker `MONGO_URL` dans un gestionnaire de secrets.
- Ajouter un utilisateur et des rôles.
- Mettre en place des sauvegardes.
- Servir l'API derrière HTTPS et un proxy inverse.
- Superviser les erreurs et les temps de réponse.

## 12. Extensions

- Authentification par JWT sur les routes de tâches.
- Rôles `admin` et `utilisateur`.
- Champ `echeance` et filtre sur les tâches en retard.
- Pagination par curseur pour de gros volumes.
- Index texte MongoDB pour la recherche.
- Interface web consommant l'API.
- Migration des données depuis la version SQL.

## Lien avec le cours Python

Le [cours Python](https://github.com/yugmerabtene/python) a construit un
distributeur avec un stockage JSON local. Ce
projet conserve les mêmes principes (validation, persistance, séparation des
responsabilités) mais avec une API HTTP, une base MongoDB et une documentation
Swagger générée automatiquement.

## Ce qu'il faut retenir

- FastAPI expose l'API, Pydantic valide, MongoDB stocke.
- `ObjectId` doit être converti en chaîne.
- Les filtres MongoDB sont des dictionnaires.
- La pagination évite de renvoyer toute la collection.
- Les index accélèrent les requêtes.
- `mongomock` permet de tester sans serveur.
- Swagger UI suffit pour vérifier toutes les routes.

---

Précédent : [MongoDB](20-mongodb.md) | Fin du cours — retour au [sommaire](README.md)
