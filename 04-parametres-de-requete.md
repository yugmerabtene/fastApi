# Chapitre 04 — Query parameters

## Projet fil rouge — où en est-on ?

```text
todo_app/
└── main.py        ← [MODIFIÉ] on ajoute des query parameters (?skip=&limit=)
```

Tous les codes vont dans **`todo_app/main.py`**.

---

## Objectifs

- Déclarer des query parameters.
- Gérer les paramètres optionnels et les valeurs par défaut.
- Distinguer path parameters et query parameters.
- Typer les booléens et les listes.

---

## 1. Qu'est-ce qu'un query parameter ?

Ce sont les paramètres situés **après le `?`** dans l'URL :

```text
GET /items/?skip=0&limit=10
```

Ils ne sont **pas** dans le path de la route. On les déclare simplement comme arguments de la fonction **qui ne figurent pas dans le path** :

**Fichier : `todo_app/main.py`**

```python
faux_items = [{"nom": "Item1"}, {"nom": "Item2"}, {"nom": "Item3"}]


@app.get("/items/")
def lire_items(skip: int = 0, limit: int = 10):
    return faux_items[skip : skip + limit]
```

**Résultats attendus**

```text
GET /items/                  -> 200  [{"nom":"Item1"},{"nom":"Item2"},{"nom":"Item3"}]
GET /items/?skip=0&limit=2   -> 200  [{"nom":"Item1"},{"nom":"Item2"}]
```

- `skip` et `limit` sont des **query parameters** (car absents du path `/items/`).
- Leurs valeurs par défaut (`0`, `10`) les rendent **optionnels**.
- La conversion en `int` et la validation sont automatiques.

## 2. Query parameter optionnel sans valeur par défaut

En Python, pour rendre un paramètre optionnel, on lui donne une valeur par défaut. On utilise souvent `None` :

**Fichier : `todo_app/main.py`**

```python
@app.get("/items/{item_id}")
def lire_item(item_id: int, q: str | None = None):
    if q:
        return {"item_id": item_id, "q": q}
    return {"item_id": item_id}
```

**Résultats attendus**

```text
GET /items/3              -> 200  {"item_id":3}
GET /items/3?q=salut      -> 200  {"item_id":3,"q":"salut"}
```

- `item_id` : **path parameter**.
- `q` : **query parameter** (car pas dans le path) et **optionnel**.

> `str | None = None` est la syntaxe moderne (Python 3.10+). Pour les versions antérieures : `Optional[str] = None` depuis `typing`.

## 3. Valeurs par défaut typées

```python
@app.get("/items/")
def lire_items(q: str, skip: int = 0, limit: int = 10):
    ...
```

Ici `q` est **requis**, tandis que `skip` et `limit` sont optionnels (valeurs par défaut).

FastAPI sait si un paramètre est requis ou optionnel selon qu'il a une valeur par défaut ou non :

| Déclaration | Requis ? |
|-------------|----------|
| `q: str` | Oui (pas de défaut) |
| `q: str = "defaut"` | Non |
| `q: str \| None = None` | Non |

## 4. Les booléens

FastAPI convertit les chaînes en booléens de façon standard :

**Fichier : `todo_app/main.py`**

```python
@app.get("/flags")
def flags(court: bool = False):
    return {"court": court}
```

**Résultats attendus**

```text
GET /flags               -> 200  {"court":false}
GET /flags?court=true    -> 200  {"court":true}
GET /flags?court=1       -> 200  {"court":true}
GET /flags?court=yes     -> 200  {"court":true}
GET /flags?court=off     -> 200  {"court":false}
```

Les valeurs `0`, `false`, `off`, `no`, `n` deviennent `false`.

## 5. Query parameters multiples / listes

Pour recevoir plusieurs valeurs pour un même nom, on utilise une annotation `list` **avec `Query`** :

**Fichier : `todo_app/main.py`** (pensez à importer `Query`)

```python
from fastapi import Query


@app.get("/elements/")
def lire_elements(q: list[str] | None = Query(default=None)):
    return {"q": q}
```

**Résultat attendu** : `GET /elements/?q=a&q=b&q=c` → `{"q":["a","b","c"]}`.

> Important : pour les listes de query parameters, déclarez explicitement `Query(default=...)`. Un simple `= None` ou `= []` sans `Query` ne déclenche pas la lecture des valeurs répétées (comportement constaté sur FastAPI 0.165).

## 6. Path parameters et query parameters

| Type | Emplacement | Exemple | Déclaration |
|------|-------------|---------|-------------|
| Path | Dans l'URL | `/items/42` | Indiqué par `{item_id}` dans la route |
| Query | Après `?` | `/items?q=texte` | Argument **absent** du path |

**Fichier : `todo_app/main.py`**

```python
@app.get("/users/{user_id}/items/{item_id}")
def lire(user_id: int, item_id: str, q: str | None = None, court: bool = False):
    # user_id, item_id -> path
    # q, court -> query
    ...
```

**Résultat attendu** : `GET /users/1/items/x?q=hi&court=on` → `{"user_id":1,"item_id":"x","q":"hi","court":true}`.

## 7. Valeurs par défaut avec `Query`

Pour des validations et des métadonnées plus poussées (longueur min/max, regex, description), on utilise `Query` (voir le chapitre suivant) :

```python
@app.get("/recherche/")
def recherche(q: str | None = Query(default=None, max_length=50)):
    ...
```

**Résultat attendu** : `GET /recherche/?q=` + 51 caractères → `422`.

## Vérifier dans Swagger

Tester dans `/docs` :

- `GET /items/?skip=0&limit=2` : deux premiers éléments ;
- `GET /flags?court=true` : `{"court":true}` ;
- `GET /elements/?q=a&q=b&q=c` : `{"q":["a","b","c"]}` ;
- `GET /recherche/?q=` suivi de 51 caractères : `422`.

## Points clés

- Les paramètres **absents du path** sont des query parameters.
- Une valeur par défaut les rend **optionnels**.
- Les types assurent conversion + validation automatiques.
- Les booléens acceptent `true/false`, `1/0`, `yes/no`, `on/off`.
- Une annotation `list[...]` avec `Query` permet de recevoir plusieurs valeurs.

---

Précédent : [Path parameters](03-parametres-de-chemin.md) | Suivant : [Request body](05-corps-de-requete.md)
