# Chapitre 07 — Modèles Pydantic avancés

## Projet fil rouge — où en est-on ?

```text
todo_app/
└── main.py        ← [MODIFIÉ] modèles imbriqués et validation de champs
```

Tous les codes vont dans **`todo_app/main.py`**.

> Conseil d'architecture : dans un vrai projet, les modèles Pydantic vivent dans `schemas.py` et les modèles ORM dans `models.py`. Nous ferons ce découpage au chapitre 15. Ici, on reste dans `main.py` pour la lisibilité.

---

## Objectifs

- Définir des modèles imbriqués et des listes de modèles.
- Valider les champs avec `Field`.
- Utiliser les types riches (`set`, `datetime`, `UUID`...).
- Insérer un modèle dans le corps avec ou sans enveloppe.

---

## 1. Modèles imbriqués

Un modèle peut contenir un autre modèle :

**Fichier : `todo_app/main.py`**

```python
from pydantic import BaseModel


class Image(BaseModel):
    url: str
    nom: str


class Item(BaseModel):
    nom: str
    description: str | None = None
    prix: float
    taxe: float | None = None
    image: Image | None = None
```

Le JSON accepté :

```json
{
  "nom": "Clavier",
  "prix": 49.9,
  "image": {"url": "http://x/y.png", "nom": "clavier.png"}
}
```

**Résultat attendu** : l'`image` est validée récursivement ; une `image` mal formée renvoie `422`.

## 2. Listes et ensembles de modèles

**Fichier : `todo_app/main.py`**

```python
class Offre(BaseModel):
    nom: str
    description: str | None = None
    items: list[Item]
```

On peut aussi déclarer un corps qui **est directement une liste** :

```python
@app.post("/images/multiple/")
def creer_images(images: list[Image]):
    return images
```

**Résultat attendu** : `POST /images/multiple/` avec `[{"url":"u","nom":"n"},{"url":"u2","nom":"n2"}]` →

```json
[{"url":"u","nom":"n"},{"url":"u2","nom":"n2"}]
```

## 3. Contraintes avec `Field`

`Field` ajoute des validations et des métadonnées aux **champs** d'un modèle :

**Fichier : `todo_app/main.py`**

```python
from pydantic import BaseModel, Field


class Item(BaseModel):
    nom: str
    description: str | None = Field(default=None, max_length=300)
    prix: float = Field(gt=0, description="Le prix doit être supérieur à zéro")
    taxe: float | None = None
    tags: set[str] = set()
```

- `gt=0` : le prix doit être **strictement** positif.
- `max_length=300` : description limitée à 300 caractères.
- `description=...` : documentation du champ dans OpenAPI.

| Pour un champ | Exemples de paramètres `Field` |
|---------------|-------------------------------|
| Nombre | `gt`, `ge`, `lt`, `le`, `multiple_of` |
| Chaîne | `min_length`, `max_length`, `pattern` |
| Liste/ensemble | `min_length`, `max_length` |
| Général | `default`, `description`, `title`, `alias`, `examples` |

> En Pydantic v2, `Field` remplace certains mots-clés : `min_items` → `min_length`, `allow_mutation` → `frozen`, etc.

**Résultats attendus**

```text
PUT prix=49.9  -> 200
PUT prix=0     -> 422  {"detail":[{"type":"greater_than","loc":["body","prix"],"ctx":{"gt":0.0}}]}
description de 301 caractères -> 422  (max_length=300)
```

## 4. Types riches

Pydantic gère nativement de nombreux types :

**Fichier : `todo_app/main.py`**

```python
from datetime import datetime
from uuid import UUID


class Evenement(BaseModel):
    id: UUID
    nom: str
    debut: datetime
    tags: set[str] = set()
```

- `UUID` : validation du format UUID.
- `datetime` : lecture ISO 8601 (`2026-01-01T10:00:00`).
- `set[str]` : dédoublonne les valeurs (utile pour les tags).

**Résultat attendu** pour `tags: ["a","b","a"]` → `["a","b"]` dans la réponse (l'ordre peut varier, un `set` n'étant pas ordonné).

## 5. Insertion d'un modèle dans le corps

### Cas normal

**Fichier : `todo_app/main.py`**

```python
@app.put("/items/{item_id}")
def maj_item(item_id: int, item: Item):
    return {"item_id": item_id, **item.model_dump()}
```

Le corps attendu est **directement** l'objet `Item` :

```json
{"nom": "Clavier", "prix": 49.9}
```

**Résultat attendu** :

```json
{"item_id":9,"nom":"Clavier","description":null,"prix":49.9,"taxe":null,"tags":[],"image":null}
```

### Avec enveloppe (embed)

Si vous voulez un corps du type `{"item": {...}}`, utilisez `Body(embed=True)` :

**Fichier : `todo_app/main.py`**

```python
from typing import Annotated

from fastapi import Body


@app.put("/items-embed/{item_id}")
def maj_item_embed(item_id: int, item: Annotated[Item, Body(embed=True)]):
    return {"item_id": item_id, **item.model_dump()}
```

Corps attendu : `{"item": {"nom": "Souris", "prix": 5.0}}`.

**Résultat attendu** :

```json
{"item_id":3,"nom":"Souris","description":null,"prix":5.0,"taxe":null,"tags":[],"image":null}
```

## 6. Sérialiser / désérialiser (Pydantic v2)

```python
item = Item(nom="Clavier", prix=49.9)
item.model_dump()          # -> dict
item.model_dump_json()     # -> str JSON
Item.model_validate({...}) # -> Item (validation manuelle)
```

En Pydantic v1 c'était `dict()`, `json()` et `parse_obj()`.

## Vérifier dans Swagger

Tester dans `/docs` :

- `PUT /items/9` avec un modèle imbriqué (`image`, `tags`) : `200` ;
- `PUT /items/9` avec `prix` à `0` : `422` ;
- `POST /offres/` avec une liste d'items : `200` ;
- `POST /images/multiple/` avec une liste d'images : `200` ;
- `PUT /items-embed/3` avec `{"item":{"nom":"Souris","prix":5.0}}` : `200`.

## Points clés

- Les modèles peuvent **s'imbriquer** et contenir des **listes** d'autres modèles.
- `Field` ajoute contraintes et métadonnées par champ.
- Pydantic prend en charge les types riches (`UUID`, `datetime`, `set`, etc.).
- `Body(embed=True)` enveloppe un modèle dans une clé.
- `model_dump()` / `model_dump_json()` pour sérialiser (v2).

---

Précédent : [Validations avancées](06-validations-avancees.md) | Suivant : [Modèles de réponse](08-modeles-de-reponse.md)
