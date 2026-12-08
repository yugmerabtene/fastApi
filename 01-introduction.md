# Chapitre 01 — Introduction à FastAPI

## Projet fil rouge — où en est-on ?

À ce stade, **aucun fichier de projet** : on découvre FastAPI. Le projet `todo_app/` sera créé au chapitre 02.

Le code d'aperçu ci-dessous peut être testé dans un fichier isolé `exemple_intro.py` (hors projet, pour essai uniquement).

---

## Objectifs

- Comprendre ce qu'est FastAPI et le problème qu'il résout.
- Connaître ses avantages et les standards sur lesquels il repose.
- Situer FastAPI par rapport aux autres frameworks Python.

---

## 1. Qu'est-ce que FastAPI ?

**FastAPI** est un framework web Python moderne, conçu pour créer des **API HTTP** (REST, JSON) rapidement et avec moins d'erreurs.

Il repose sur deux briques majeures :

- **Starlette** : pour la partie web (routes, requêtes/réponses, WebSocket, middleware).
- **Pydantic** : pour la validation des données et la sérialisation via les *type hints* Python.

FastAPI repose sur l'architecture **ASGI** (Asynchronous Server Gateway Interface), ce qui le rend compatible avec le code asynchrone (`async`/`await`) et lui confère d'excellentes performances.

## 2. Les points forts

| Avantage | Explication |
|----------|-------------|
| **Rapide** | Très hautes performances, comparables à celles de Node.js et Go (grâce à Starlette/Uvicorn). |
| **Rapide à développer** | Augmente fortement la productivité (moins de code, moins d'erreurs). |
| **Moins d'erreurs** | Validation automatique des entrées et sorties par Pydantic. |
| **Intuitif** | Excellente autocomplétion dans les éditeurs grâce aux types Python. |
| **Standard** | Documentation OpenAPI et JSON Schema générée automatiquement. |
| **Documentation automatique** | Interfaces Swagger UI et ReDoc fournies sans effort. |
| **Typé** | Fondé sur les annotations de types Python (PEP 484). |

## 3. Les standards respectés

FastAPI génère automatiquement un schéma **OpenAPI** et des définitions **JSON Schema** à partir de votre code. Cela permet :

- une documentation interactive (`/docs`, `/redoc`) ;
- la génération automatique de clients (SDK) pour de nombreux langages ;
- l'interopérabilité avec les outils de l'écosystème OpenAPI.

## 4. Un avant-goût exécutable

**Fichier : `exemple_intro.py`** (fichier d'essai, hors projet)

```python
from fastapi import FastAPI

app = FastAPI()


@app.get("/")
def lire_racine():
    return {"message": "Bonjour le monde"}


@app.get("/items/{item_id}")
def lire_item(item_id: int, q: str | None = None):
    return {"item_id": item_id, "q": q}
```

Lancer :

```bash
uvicorn exemple_intro:app --reload
```

**Résultats attendus**

```text
GET /                       -> 200  {"message":"Bonjour le monde"}
GET /items/5                -> 200  {"item_id":5,"q":null}
GET /items/5?q=test         -> 200  {"item_id":5,"q":"test"}
GET /items/abc              -> 422  (item_id doit être un entier)
GET /docs                   -> 200  (documentation interactive)
GET /openapi.json           -> 200  (schéma OpenAPI)
```

En quelques lignes :

- une route `GET /` ;
- une route `GET /items/{item_id}` avec un paramètre de chemin **typé en entier** (validation automatique) ;
- un paramètre de requête optionnel `q` ;
- une documentation interactive disponible sur `/docs`.

## 5. FastAPI face aux autres frameworks

| Framework | Style | Points distinctifs |
|-----------|-------|--------------------|
| **FastAPI** | ASGI, asynchrone | Typage, validation automatique, documentation automatique, très rapide |
| **Flask** | WSGI, synchrone | Minimaliste, très flexible, pas de validation intégrée |
| **Django / DRF** | WSGI/ASGI, tout inclus | ORM, administration, vaste écosystème, plus lourd |
| **Starlette** | ASGI, bas niveau | Base de FastAPI, sans la validation Pydantic |

FastAPI est idéal pour les **API modernes**, les microservices, les services serveur d'applications web ou mobiles, et les applications nécessitant de la performance et une documentation automatique.

## 6. Que faut-il pour commencer ?

- Python 3.8 ou plus récent.
- Le paquet `fastapi[standard]` qui inclut le serveur `uvicorn`, le client de test, etc.

```bash
pip install "fastapi[standard]"
```

> Astuce : on installe la variante `[standard]` car elle embarque `uvicorn`, `httpx`, la CLI `fastapi` et d'autres outils pratiques pour le développement.

## Vérifier dans Swagger

Lancer l'application, ouvrir <http://127.0.0.1:8000/docs>, puis exécuter :

- `GET /` : `{"message":"Bonjour le monde"}` ;
- `GET /items/5?q=test` : `{"item_id":5,"q":"test"}`.

## Points clés

- FastAPI = **Starlette** (web) + **Pydantic** (validation).
- Fondé sur les **types Python** → validation et documentation automatiques.
- Respecte les standards **OpenAPI** et **JSON Schema**.
- Idéal pour des API performantes, typées et bien documentées.

---

Chapitre suivant : [Premiers pas](02-premiers-pas.md) — on crée le projet `todo_app/`.
