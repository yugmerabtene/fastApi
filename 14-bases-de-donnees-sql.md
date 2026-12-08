# Chapitre 14 — Bases de données SQL

## Projet fil rouge — où en est-on ?

On introduit notre **première séparation en fichiers** pour la persistance :

```text
todo_app/
├── database.py    ← [NOUVEAU] engine, session, get_db
├── models.py      ← [NOUVEAU] modèles ORM (tables)
├── schemas.py     ← [NOUVEAU] modèles Pydantic (I/O)
├── main.py        ← [MODIFIÉ] routes CRUD utilisant la base de données
```

> Cette architecture multi-fichiers est vérifiée par `_checks/test_ch14_files.py` (et la variante « tout dans main.py » par `_checks/test_ch14.py`).

Dépendance :

```bash
pip install sqlalchemy
```

---

## Objectifs

- Connecter FastAPI à une base SQL avec **SQLAlchemy 2.0**.
- Déclarer des modèles ORM et des schémas Pydantic.
- Utiliser une session via dépendance `yield`.
- Réaliser un CRUD complet.

---

## 1. Connexion et session — `database.py`

**Fichier : `todo_app/database.py`** (nouveau)

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

SQLALCHEMY_DATABASE_URL = "sqlite:///./todo_app.db"
# PostgreSQL : "postgresql+psycopg://user:pass@host/dbname"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},  # spécifique SQLite
)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

- `check_same_thread=False` n'est nécessaire qu'avec SQLite (requêtes exécutées sur plusieurs threads).
- `get_db` ouvre une session par requête et la ferme ensuite (via `yield`).

## 2. Modèle ORM — `models.py`

**Fichier : `todo_app/models.py`** (nouveau)

```python
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class ItemDB(Base):
    __tablename__ = "items"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    nom: Mapped[str] = mapped_column(index=True)
    prix: Mapped[float]
```

Le style typé `Mapped[...]` / `mapped_column(...)` est le style moderne de SQLAlchemy 2.0.

## 3. Schémas Pydantic — `schemas.py`

**Fichier : `todo_app/schemas.py`** (nouveau)

```python
from pydantic import BaseModel


class ItemCreate(BaseModel):
    nom: str
    prix: float


class ItemRead(BaseModel):
    id: int
    nom: str
    prix: float

    model_config = {"from_attributes": True}
```

`from_attributes=True` permet à Pydantic de lire un **objet ORM** (attributs) directement.

## 4. Créer les tables et les routes — `main.py`

**Fichier : `todo_app/main.py`** (nouveau contenu)

```python
from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from database import engine, get_db
from models import Base, ItemDB
from schemas import ItemCreate, ItemRead

Base.metadata.create_all(bind=engine)

app = FastAPI()


@app.post("/items/", response_model=ItemRead, status_code=201)
def creer_item(item: ItemCreate, db: Session = Depends(get_db)):
    obj = ItemDB(nom=item.nom, prix=item.prix)
    db.add(obj)
    db.commit()
    db.refresh(obj)      # récupère l'id généré
    return obj


@app.get("/items/", response_model=list[ItemRead])
def lister_items(db: Session = Depends(get_db)):
    return db.scalars(select(ItemDB)).all()


@app.get("/items/{item_id}", response_model=ItemRead)
def lire_item(item_id: int, db: Session = Depends(get_db)):
    obj = db.get(ItemDB, item_id)
    if obj is None:
        raise HTTPException(status_code=404, detail="Item introuvable")
    return obj
```

> Selon que vous lancez depuis `todo_app/` ou `todo_app/app/`, les imports seront `from database import ...` ou `from .database import ...` (voir chapitre 15).

**Résultats attendus**

```text
POST /items/  {"nom":"Clavier","prix":49.9}
  -> 201  {"id":1,"nom":"Clavier","prix":49.9}

GET /items/
  -> 200  [{"id":1,"nom":"Clavier","prix":49.9}]

GET /items/999
  -> 404  {"detail":"Item introuvable"}
```

Points importants :

- `db.add` + `db.commit` insèrent l'objet.
- `db.refresh` recharge l'objet (récupère `id`).
- `db.scalars(select(...)).all()` liste les résultats (SQLAlchemy 2.0).
- `db.get(Model, pk)` récupère par clé primaire.

## 5. Mise à jour et suppression

**Fichier : `todo_app/main.py`** (ajout)

```python
@app.patch("/items/{item_id}", response_model=ItemRead)
def maj_item(item_id: int, data: ItemCreate, db: Session = Depends(get_db)):
    obj = db.get(ItemDB, item_id)
    if obj is None:
        raise HTTPException(status_code=404, detail="Item introuvable")
    obj.nom = data.nom
    obj.prix = data.prix
    db.commit()
    db.refresh(obj)
    return obj


@app.delete("/items/{item_id}", status_code=204)
def supprimer_item(item_id: int, db: Session = Depends(get_db)):
    obj = db.get(ItemDB, item_id)
    if obj is None:
        raise HTTPException(status_code=404, detail="Item introuvable")
    db.delete(obj)
    db.commit()
```

**Résultats attendus**

```text
PATCH /items/1  {"nom":"Souris","prix":19.0}  -> 200  {"id":1,"nom":"Souris","prix":19.0}
DELETE /items/1                               -> 204  (pas de contenu)
```

## 6. Version asynchrone

Pour de meilleures performances, on peut utiliser SQLAlchemy en mode asynchrone :

```python
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

engine = create_async_engine("sqlite+aiosqlite:///./todo_app.db")
AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False)


async def get_db():
    async with AsyncSessionLocal() as session:
        yield session
```

Les routes deviennent `async def` et utilisent `await session.execute(...)` (voir chapitre 18).

## 7. Bonnes pratiques

- Une session par requête (`yield`).
- Ne pas exposer les modèles ORM directement : utilisez `response_model`.
- Utiliser **Alembic** pour les migrations (plutôt que `create_all`).
- Paramétrer la connexion via variables d'environnement.
- Indexer les colonnes filtrées/triées.

## Vérifier dans Swagger

Tester dans `/docs` :

- `POST /items/` avec `{"nom":"Clavier","prix":49.9}` : `201` avec un `id` ;
- `GET /items/` : liste contenant l'item ;
- `GET /items/{id}` avec l'identifiant créé : `200` ;
- `GET /items/999` : `404`.

## Points clés

- Architecture : `database.py` (connexion), `models.py` (ORM), `schemas.py` (Pydantic).
- Session injectée par `Depends` avec `yield`.
- Convertir ORM → Pydantic avec `from_attributes=True`.
- CRUD : `add`/`commit`/`refresh`, `select`, `get`, `delete`.
- Pour la production : PostgreSQL + migrations Alembic.

---

Précédent : [Middleware et CORS](13-middleware-et-cors.md) | Suivant : [Structure d'application](15-structure-application.md)
