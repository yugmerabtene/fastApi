# Chapitre 11 — Dependencies et dependency injection

## Projet fil rouge — où en est-on ?

```text
todo_app/
└── main.py        ← [MODIFIÉ] dependencies partagées et authentification par en-tête
```

Tous les codes vont dans **`todo_app/main.py`**.

> Conseil d'architecture : les dependencies partagées (authentification, base de données) iront dans `app/dependencies.py` au chapitre 15.

---

## Objectifs

- Comprendre le système de dependency injection de FastAPI.
- Partager de la logique entre routes.
- Créer des sub-dependencies et des dependencies `yield`.
- Utiliser des classes comme dependencies.

---

## 1. Qu'est-ce qu'une dependency ?

Une **dependency** est une fonction (ou classe) dont votre *route* dépend. FastAPI l'exécute automatiquement et passe le résultat à votre fonction. C'est le mécanisme de **dependency injection** (DI).

**Fichier : `todo_app/main.py`**

```python
from typing import Annotated

from fastapi import Depends, FastAPI, Header, HTTPException

app = FastAPI()


def verif_token(x_token: Annotated[str | None, Header()] = None):
    if x_token != "secret":
        raise HTTPException(status_code=400, detail="X-Token invalide")
    return x_token


@app.get("/secure/")
def secure(token: Annotated[str, Depends(verif_token)]):
    return {"token": token}
```

**Résultats attendus**

```text
GET /secure/                          -> 400  {"detail":"X-Token invalide"}
GET /secure/ (x-token: bad)           -> 400  {"detail":"X-Token invalide"}
GET /secure/ (x-token: secret)        -> 200  {"token":"secret"}
```

- `Depends(verif_token)` indique à FastAPI de **lancer** `verif_token`.
- La valeur retournée est injectée dans `token`.
- La dependency peut recevoir ses **propres** paramètres (ici un `Header`).

## 2. Dependencies partagées

On extrait une logique commune (pagination, filtres, authentification...) dans une dependency :

**Fichier : `todo_app/main.py`**

```python
def get_query(q: str | None = None):
    return q or "defaut"


@app.get("/sub/")
def sub(q: Annotated[str, Depends(get_query)]):
    return {"q": q}
```

**Résultats attendus**

```text
GET /sub/          -> 200  {"q":"defaut"}
GET /sub/?q=abc    -> 200  {"q":"abc"}
```

## 3. Sub-dependencies

Une dependency peut dépendre d'une autre :

**Fichier : `todo_app/main.py`**

```python
def gestionnaire(q: Annotated[str, Depends(get_query)]):
    return q


@app.get("/sub2/")
def sub2(q: Annotated[str, Depends(gestionnaire)]):
    return {"q": q}
```

**Résultat attendu** : `GET /sub2/?q=abc` → `{"q":"abc"}`. FastAPI résout la chaîne `sub2` → `gestionnaire` → `get_query`.

## 4. Classes comme dependencies

Une classe peut servir de dependency : son constructeur reçoit les paramètres.

**Fichier : `todo_app/main.py`**

```python
class CommonParams:
    def __init__(self, skip: int = 0, limit: int = 10):
        self.skip = skip
        self.limit = limit


@app.get("/items/")
def read_items(commons: Annotated[CommonParams, Depends()]):
    return {"skip": commons.skip, "limit": commons.limit}
```

**Résultat attendu** : `GET /items/?skip=5&limit=20` → `{"skip":5,"limit":20}`.

- `Depends()` sans argument sur une classe → FastAPI instancie la classe en lisant ses paramètres.
- Réutilisable sur de nombreuses routes.

## 5. Dependencies `yield` (préparation et libération)

Idéal pour ouvrir une ressource (session de base de données, connexion) puis la fermer :

**Fichier : `todo_app/main.py`**

```python
async def get_db():
    db = {"open": True}          # préparation
    try:
        yield db                 # valeur injectée
    finally:
        db["open"] = False       # libération


@app.get("/db/")
def use_db(db: Annotated[dict, Depends(get_db)]):
    return {"open": db["open"]}
```

**Résultat attendu** : `GET /db/` → `{"open":true}` (la libération s'exécute après la réponse).

Le code après `yield` s'exécute **après** la réponse (même en cas d'erreur). C'est la façon idiomatique de gérer les sessions SQLAlchemy (chapitre 14).

## 6. Dependencies au niveau de l'application / routeur

On peut appliquer des dependencies à toutes les routes :

```python
from fastapi import Depends, FastAPI

app = FastAPI(dependencies=[Depends(verif_token)])


# ou par routeur
# router = APIRouter(dependencies=[Depends(verif_token)])
```

Utile pour imposer une authentification globale.

## 7. Tester le graphe de dependencies

```python
@app.get("/debug/", dependencies=[Depends(verif_token)])
def debug():
    return {"ok": True}
```

**Résultat attendu** : sans `x-token: secret` → `400` ; avec → `200 {"ok":true}`.

## Vérifier dans Swagger

Tester dans `/docs` :

- `GET /items/?skip=5&limit=20` : `{"skip":5,"limit":20}` ;
- `GET /db/` : `{"open":true}` ;
- `GET /secure/` avec l'en-tête `x-token: secret` : `200` ;
- `GET /secure/` sans en-tête : `400` ;
- `GET /sub/?q=abc` : `{"q":"abc"}`.

## Points clés

- `Depends(fonction)` injecte le résultat d'une fonction dans une route.
- Les dependencies peuvent avoir leurs propres paramètres et dependencies.
- Une classe peut être une dependency (`Depends()` sans argument).
- `yield` permet une préparation et une libération fiables des ressources (connexions, base de données).
- `dependencies=[...]` s'applique à l'app ou à un routeur.

---

Précédent : [Formulaires et fichiers](10-formulaires-et-fichiers.md) | Suivant : [Sécurité](12-securite.md)
