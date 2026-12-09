# Chapitre 15 — Structure d'une grande application

## Projet fil rouge — où en est-on ?

On **restructure** le projet en package `app/`. Après ce chapitre :

```text
todo_app/
├── app/
│   ├── __init__.py
│   ├── main.py              ← [NOUVEAU] création de l'app + include_router
│   └── routers/
│       ├── __init__.py
│       ├── items.py         ← [NOUVEAU]
│       └── users.py         ← [NOUVEAU]
```

Les fichiers `database.py`, `models.py`, `schemas.py` du chapitre 14 migrent dans `app/` (mêmes contenus, imports relatifs).

> Architecture vérifiée par `_checks/test_ch15.py` (dossier miroir `_checks/struct_app/`).

---

## Objectifs

- Organiser le code en plusieurs fichiers/modules.
- Créer des routeurs avec `APIRouter`.
- Composer une application modulaire (préfixes, tags, dependencies).

---

## 1. Pourquoi structurer ?

Dans un projet réel, tout mettre dans `main.py` devient vite ingérable. On découpe par **domaine** : `users`, `items`, `auth`, etc. FastAPI fournit `APIRouter` pour regrouper des routes.

## 2. `APIRouter`

Un routeur fonctionne comme une mini-application :

**Fichier : `todo_app/app/routers/items.py`** (nouveau)

```python
from fastapi import APIRouter

router = APIRouter(prefix="/items", tags=["items"])


@router.get("/")
def list_items():
    return [{"nom": "A"}]


@router.get("/{item_id}")
def get_item(item_id: int):
    return {"item_id": item_id}
```

- `prefix="/items"` : préfixe ajouté à toutes les routes du routeur.
- `tags=["items"]` : regroupement dans la documentation.

## 3. Un second routeur

**Fichier : `todo_app/app/routers/users.py`** (nouveau)

```python
from fastapi import APIRouter

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/")
def list_users():
    return [{"username": "alice"}]
```

## 4. Assembler l'application

**Fichier : `todo_app/app/main.py`** (nouveau)

```python
from fastapi import FastAPI

from .routers import items, users

app = FastAPI()
app.include_router(users.router)
app.include_router(items.router)
```

`include_router` intègre les routes du routeur à l'application, en conservant préfixe et tags.

Lancement (depuis `todo_app/`) :

```bash
uvicorn app.main:app --reload
```

**Résultats attendus**

```text
GET /items/    -> 200  [{"nom":"A"}]
GET /items/5   -> 200  {"item_id":5}
GET /users/    -> 200  [{"username":"alice"}]
```

Dans `/docs`, deux groupes de tags apparaissent : `items` et `users`.

## 5. Arborescence typique

```text
app/
├── __init__.py
├── main.py              # création de l'app + include_router
├── database.py          # engine, SessionLocal, get_db
├── models.py            # modèles SQLAlchemy
├── schemas.py           # modèles Pydantic
├── dependencies.py      # dependencies partagées (authentification, base de données...)
└── routers/
    ├── __init__.py
    ├── items.py
    └── users.py
```

## 6. Options d'inclusion

`include_router` accepte de nombreuses options :

**Fichier : `todo_app/app/main.py`**

```python
app.include_router(
    items.router,
    prefix="/api/v1",         # préfixe ajouté
    tags=["v1"],              # tags supplémentaires
    dependencies=[Depends(verif_token)],  # appliquées à toutes les routes
    responses={404: {"description": "Introuvable"}},  # réponses communes
)
```

Combinaison des préfixes : `prefix` du routeur + `prefix` de `include_router`. Ici `/api/v1/items/...`.

**Résultat attendu** : `GET /api/v1/items/5` → `{"item_id":5}`.

## 7. Séparer les dependencies

On peut définir une dependency commune (authentification, base de données) et l'appliquer à un routeur entier :

**Fichier : `todo_app/app/routers/items.py`**

```python
from fastapi import APIRouter, Depends

router = APIRouter(
    prefix="/items",
    tags=["items"],
    dependencies=[Depends(get_current_user)],
    responses={404: {"description": "Item introuvable"}},
)
```

**Résultat attendu** : toute route de ce routeur exige un utilisateur authentifié (sinon `401`).

## 8. Points d'entrée multiples

On peut avoir plusieurs routeurs par domaine et même plusieurs applications (ex. `app` publique et `admin`). Uvicorn cible `module:app` :

```bash
uvicorn app.main:app --reload
```

## 9. Bon plan de découpage

- **Par domaine métier** (users, items, commandes...).
- **Une couche par responsabilité** : routes, schémas, modèles, services.
- **Dependencies partagées** centralisées.
- **Config** via `pydantic-settings` (variables d'environnement).

## Vérifier dans Swagger

Tester dans `/docs` :

- `GET /items/` : `[{"nom":"A"}]` ;
- `GET /items/5` : `{"item_id":5}` ;
- `GET /users/` : `[{"username":"alice"}]`.

Les groupes de tags `items` et `users` doivent apparaître dans la documentation.

## Points clés

- `APIRouter` regroupe des routes par domaine.
- `prefix` et `tags` organisent URLs et documentation.
- `app.include_router(...)` compose l'application.
- On applique des dependencies/réponses à un routeur entier.
- Structurez par domaine et par responsabilité.

---

Précédent : [Bases de données SQL](14-bases-de-donnees-sql.md) | Suivant : [Background tasks et lifespan](16-taches-arriere-plan-et-lifespan.md)
