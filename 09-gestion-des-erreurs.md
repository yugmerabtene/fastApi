# Chapitre 09 — Gestion des erreurs

## Projet fil rouge — où en est-on ?

```text
todo_app/
└── main.py        ← [MODIFIÉ] erreurs HTTP et gestionnaires d'exceptions
```

Tous les codes vont dans **`todo_app/main.py`**.

---

## Objectifs

- Lever des erreurs HTTP avec `HTTPException`.
- Personnaliser le rendu des erreurs.
- Créer des gestionnaires d'exceptions pour vos propres exceptions.
- Comprendre le format d'erreur de validation (422).

---

## 1. `HTTPException`

Pour signaler une erreur au client, levez `HTTPException` :

**Fichier : `todo_app/main.py`**

```python
from fastapi import FastAPI, HTTPException

app = FastAPI()


@app.get("/items/{item_id}")
def read_item(item_id: int):
    if item_id == 404:
        raise HTTPException(
            status_code=404,
            detail="Item introuvable",
            headers={"X-Error": "not-found"},
        )
    return {"item_id": item_id}
```

- `status_code` : le code HTTP (404, 403, 401...).
- `detail` : le message renvoyé (`{"detail": "..."}`).
- `headers` : en-têtes HTTP supplémentaires.

**Résultats attendus**

```text
GET /items/5     -> 200  {"item_id":5}
GET /items/404   -> 404  {"detail":"Item introuvable"}   + en-tête X-Error: not-found
```

## 2. `HTTPException` ou `return`

- **`return`** d'un dict → réponse `200` normale.
- **`raise HTTPException`** → interrompt la requête et renvoie l'erreur.

On ne renvoie **jamais** une `HTTPException` ; on la **lève** (`raise`).

## 3. Personnaliser les erreurs de validation (422)

Par défaut, une entrée invalide renvoie un `422` détaillé. On peut le remplacer en enregistrant un gestionnaire pour `RequestValidationError` :

**Fichier : `todo_app/main.py`**

```python
from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

app = FastAPI()


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        content={"message": "Données invalides", "errors": exc.errors()},
    )
```

**Résultat attendu** : `GET /items/abc` →

```json
{
  "message": "Données invalides",
  "errors": [
    {
      "type": "int_parsing",
      "loc": ["path", "item_id"],
      "msg": "Input should be a valid integer, unable to parse string as an integer",
      "input": "abc"
    }
  ]
}
```

> Selon la version de Starlette/FastAPI, la constante peut s'appeler `HTTP_422_UNPROCESSABLE_ENTITY` (ancienne) ou `HTTP_422_UNPROCESSABLE_CONTENT` (récente). Les deux valent `422`.

## 4. Gestionnaire d'exception personnalisée

Pour une exception métier, définissez votre classe puis un gestionnaire :

**Fichier : `todo_app/main.py`**

```python
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

app = FastAPI()


class UnicornException(Exception):
    def __init__(self, name: str):
        self.name = name


@app.exception_handler(UnicornException)
async def unicorn_exception_handler(request: Request, exc: UnicornException):
    return JSONResponse(
        status_code=418,
        content={"message": f"Oups ! {exc.name} a fait une bêtise."},
    )


@app.get("/unicorns/{name}")
def read_unicorn(name: str):
    if name == "yolo":
        raise UnicornException(name=name)
    return {"unicorn_name": name}
```

**Résultat attendu** : `GET /unicorns/yolo` → `418` avec `{"message":"Oups ! yolo a fait une bêtise."}`.

Le gestionnaire est **asynchrone** (`async def`) et reçoit `request` et `exc`.

## 5. Gérer `StarletteHTTPException`

`HTTPException` de FastAPI hérite de celle de Starlette. Pour personnaliser **toutes** les erreurs HTTP (y compris les `404` de routes inexistantes) :

**Fichier : `todo_app/main.py`**

```python
from fastapi.responses import PlainTextResponse
from starlette.exceptions import HTTPException as StarletteHTTPException


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    return PlainTextResponse(str(exc.detail), status_code=exc.status_code)
```

**Résultat attendu** : `GET /route-inexistante` → texte brut du message, avec le bon statut (404).

## 6. Réutiliser les gestionnaires par défaut

Pour ajouter un traitement (log) **sans** écraser le rendu par défaut :

```python
from fastapi.exception_handlers import (
    http_exception_handler,
    request_validation_exception_handler,
)


@app.exception_handler(StarletteHTTPException)
async def custom_http_exception_handler(request, exc):
    print(f"Erreur HTTP : {exc!r}")  # journal (log)
    return await http_exception_handler(request, exc)


@app.exception_handler(RequestValidationError)
async def custom_validation_exception_handler(request, exc):
    print(f"Validation : {exc!r}")  # journal (log)
    return await request_validation_exception_handler(request, exc)
```

## 7. Codes de statut utiles

| Code | Constante | Sens |
|------|-----------|------|
| 200 | `HTTP_200_OK` | Succès |
| 201 | `HTTP_201_CREATED` | Créé |
| 204 | `HTTP_204_NO_CONTENT` | Succès sans contenu |
| 400 | `HTTP_400_BAD_REQUEST` | Requête invalide |
| 401 | `HTTP_401_UNAUTHORIZED` | Non authentifié |
| 403 | `HTTP_403_FORBIDDEN` | Authentifié mais interdit |
| 404 | `HTTP_404_NOT_FOUND` | Introuvable |
| 422 | `HTTP_422_UNPROCESSABLE_CONTENT` | Validation échouée |
| 500 | `HTTP_500_INTERNAL_SERVER_ERROR` | Erreur serveur |

## Vérifier dans Swagger

Tester dans `/docs` :

- `GET /items/5` : `200` ;
- `GET /items/404` : `404`, en-tête `X-Error: not-found` ;
- `GET /items/abc` : `422` avec le gestionnaire personnalisé ;
- `GET /unicorns/yolo` : `418` ;
- `GET /forbid/` : `403`.

## Points clés

- `raise HTTPException(...)` interrompt la requête avec un statut d'erreur.
- `detail` alimente le champ `detail` de la réponse JSON.
- On peut remplacer le rendu des erreurs de validation via `RequestValidationError`.
- `@app.exception_handler(...)` gère vos exceptions métier.
- `StarletteHTTPException` intercepte toutes les erreurs HTTP, y compris les 404 de routes.

---

Précédent : [Modèles de réponse](08-modeles-de-reponse.md) | Suivant : [Formulaires et fichiers](10-formulaires-et-fichiers.md)
