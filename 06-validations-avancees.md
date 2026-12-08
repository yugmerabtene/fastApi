# Chapitre 06 — Validations et métadonnées avancées

## Projet fil rouge — où en est-on ?

```text
todo_app/
└── main.py        ← [MODIFIÉ] on ajoute des contraintes et de la doc aux paramètres
```

Tous les codes vont dans **`todo_app/main.py`**.

---

## Objectifs

- Ajouter des contraintes de validation (`min_length`, `ge`, `le`, `pattern`...).
- Documenter les paramètres (titre, description, alias, dépréciation).
- Utiliser le style moderne `Annotated`.

---

## 1. Le style `Annotated` (recommandé)

Depuis les versions récentes, on recommande `Annotated` de `typing` pour séparer le **type** des **métadonnées** :

**Fichier : `todo_app/main.py`**

```python
from typing import Annotated

from fastapi import Query


@app.get("/items/")
def lire_items(
    q: Annotated[str | None, Query(min_length=3, max_length=50)] = None,
):
    return {"q": q}
```

**Résultats attendus**

```text
GET /items/          -> 200  {"q":null}
GET /items/?q=abc    -> 200  {"q":"abc"}
GET /items/?q=ab     -> 422  (moins de 3 caractères)
```

- `str | None` : le type.
- `Query(...)` : les métadonnées (validation, doc).
- `= None` : la valeur par défaut.

## 2. Contraintes sur les paramètres de requête

**Fichier : `todo_app/main.py`**

```python
@app.get("/items/")
def lire_items(
    q: Annotated[str | None, Query(min_length=3, max_length=50)] = None,
    skip: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 10,
):
    return {"q": q, "skip": skip, "limit": limit}
```

| Contrainte | Sens (nombres) | Sens (chaînes) |
|-----------|----------------|----------------|
| `gt`, `ge` | > et ≥ | — |
| `lt`, `le` | < et ≤ | — |
| `min_length` | — | longueur minimale |
| `max_length` | — | longueur maximale |
| `pattern` | — | expression régulière |

**Résultats attendus**

```text
GET /items/?q=ab        -> 422  {"detail":[{"type":"string_too_short",...,"ctx":{"min_length":3}}]}
GET /items/?skip=-1     -> 422  {"detail":[{"type":"greater_than_equal",...,"ctx":{"ge":0}}]}
GET /items/?limit=101   -> 422  (le=100)
GET /items/?skip=0&limit=10 -> 200 {"q":null,"skip":0,"limit":10}
```

Pour les chaînes, `min_length`/`max_length` remplacent les anciens `min_items`/`max_items`. On peut aussi utiliser `pattern="^fixedquery$"`.

## 3. Alias et dépréciation

**Fichier : `todo_app/main.py`**

```python
@app.get("/items/")
def lire_items(
    item_query: Annotated[str | None, Query(alias="item-query", deprecated=True)] = None,
):
    return {"item_query": item_query}
```

**Résultat attendu** : `GET /items/?item-query=hello` → `{"item_query":"hello"}`.

- `alias="item-query"` : le nom externe dans l'URL (`?item-query=...`) tandis que le paramètre Python reste `item_query`.
- `deprecated=True` : marque le paramètre comme obsolète dans la documentation.

## 4. Contraintes sur les paramètres de chemin

`Path` fonctionne comme `Query` mais pour les segments d'URL :

**Fichier : `todo_app/main.py`**

```python
from typing import Annotated

from fastapi import Path


@app.get("/items/{item_id}")
def lire_item(
    item_id: Annotated[int, Path(title="ID de l'item", ge=1)],
):
    return {"item_id": item_id}
```

**Résultats attendus**

```text
GET /items/5   -> 200  {"item_id":5}
GET /items/0   -> 422  {"detail":[{"type":"greater_than_equal",...,"ctx":{"ge":1}}]}
```

- La documentation affiche le titre « ID de l'item ».

> Rappel : `Path` est **toujours requis**, même si on fournit une valeur par défaut.

## 5. Métadonnées utiles

`Query`, `Path`, `Body`, `Header`, `Cookie` acceptent :

- `title` : titre affiché dans la doc.
- `description` : texte explicatif.
- `alias` : nom externe.
- `deprecated` : marque comme obsolète.
- `include_in_schema=False` : masque le paramètre de la doc.

## 6. Combiner `Path` et `Query`

**Fichier : `todo_app/main.py`**

```python
@app.get("/items/{item_id}")
def lire_item(
    item_id: Annotated[int, Path(title="ID de l'item", ge=1)],
    q: Annotated[str | None, Query(max_length=50)] = None,
):
    resultat = {"item_id": item_id}
    if q:
        resultat["q"] = q
    return resultat
```

**Résultat attendu** : `GET /items/5?q=abc` → `{"item_id":5,"q":"abc"}`.

- `item_id` : chemin, requis, `ge=1`.
- `q` : requête, optionnel, `max_length=50`.

## 7. Où sont les infos dans OpenAPI ?

Dans le schéma OpenAPI, les métadonnées apparaissent sous `schema` (visible sur `/openapi.json` et `/docs`) :

```json
{
  "name": "item_id",
  "in": "path",
  "required": true,
  "schema": {
    "type": "integer",
    "minimum": 1,
    "title": "ID de l'item"
  }
}
```

## Vérifier dans Swagger

Tester dans `/docs` :

- `GET /items/?q=abc&skip=0&limit=10` : `200` ;
- `GET /items/?q=ab` : `422` (minimum 3 caractères) ;
- `GET /items/?skip=-1` : `422` ;
- `GET /items/?item-query=hello` : `item_query` vaut `hello` ;
- `GET /items/0` : `422` (identifiant minimum 1).

## Points clés

- `Annotated[type, Query(...)]` / `Path(...)` est le style moderne recommandé.
- Contraintes numériques : `gt`, `ge`, `lt`, `le`.
- Contraintes de chaînes : `min_length`, `max_length`, `pattern`.
- `alias`, `title`, `description`, `deprecated` enrichissent la doc.
- `Path` est toujours requis.

---

Précédent : [Corps de requête](05-corps-de-requete.md) | Suivant : [Modèles Pydantic](07-modeles-pydantic.md)
