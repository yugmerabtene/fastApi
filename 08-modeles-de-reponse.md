# Chapitre 08 — Modèles de réponse

## Projet fil rouge — où en est-on ?

```text
todo_app/
└── main.py        ← [MODIFIÉ] contrôle de la sortie (response_model) et codes HTTP
```

Tous les codes vont dans **`todo_app/main.py`**. Plus tard (chapitre 15), ces modèles iront dans `schemas.py`.

---

## Objectifs

- Contrôler précisément ce que l'API renvoie avec `response_model`.
- Filtrer les champs sensibles (mot de passe, etc.).
- Utiliser les codes de statut et les modèles « extra ».

---

## 1. Le problème : ne pas tout exposer

Imaginez un modèle d'entrée contenant un mot de passe :

**Fichier : `todo_app/main.py`**

```python
from pydantic import BaseModel


class UserIn(BaseModel):
    username: str
    password: str
    email: str
```

Si on renvoie directement l'utilisateur, le mot de passe est exposé. On définit alors un modèle de **sortie** :

```python
class UserOut(BaseModel):
    username: str
    email: str
```

## 2. `response_model`

Le paramètre `response_model` indique à FastAPI le modèle à utiliser pour **filtrer et valider** la réponse :

**Fichier : `todo_app/main.py`**

```python
from fastapi import FastAPI

app = FastAPI()


@app.post("/user/", response_model=UserOut)
def create_user(user: UserIn):
    return user
```

**Résultat attendu** : `POST /user/` avec `{"username":"bob","password":"secret","email":"b@x.com"}` →

```json
{"username":"bob","email":"b@x.com"}
```

- En interne, `user` contient `password`.
- La réponse est **filtrée** selon `UserOut` → `password` disparaît.
- La documentation reflète le schéma de `UserOut`.

## 3. Annotation de retour comme équivalent

Depuis les versions récentes, on peut déclarer le modèle de retour directement :

**Fichier : `todo_app/main.py`**

```python
@app.post("/users-return/")
def create_user_return(user: UserIn) -> UserOut:
    return user
```

**Résultat attendu** : même sortie que ci-dessus (`password` filtré).

Le filtrage est équivalent à `response_model=UserOut`. C'est plus concis et l'éditeur vérifie le type.

## 4. Filtrer les champs non renseignés

Par défaut, FastAPI inclut tous les champs du modèle, même ceux laissés à leur valeur par défaut. Pour n'inclure que les champs **explicitement fournis** :

**Fichier : `todo_app/main.py`**

```python
class Item(BaseModel):
    name: str
    description: str | None = None
    price: float
    tax: float | None = None


inventory = {
    "foo": {"name": "Foo", "price": 50.2},
    "bar": {"name": "Bar", "description": "The bartenders", "price": 62, "tax": 20.2},
}


@app.get("/items/{item_id}/name", response_model=Item, response_model_exclude_unset=True)
def read_item_name(item_id: str):
    return inventory[item_id]
```

**Résultat attendu** : `GET /items/foo/name` → `{"name":"Foo","price":50.2}` (pas de `description`/`tax`).

Sans l'option, on aurait `{"name":"Foo","description":null,"price":50.2,"tax":null}`.

Autres options de `response_model_*` :

| Option | Effet |
|--------|-------|
| `response_model_exclude_unset=True` | Exclut les champs non fournis |
| `response_model_exclude_none=True` | Exclut les champs `None` |
| `response_model_include={"a", "b"}` | Garde seulement ces champs |
| `response_model_exclude={"secret"}` | Retire ces champs |

## 5. Réponse de type liste

**Fichier : `todo_app/main.py`**

```python
@app.get("/items-list/", response_model=list[Item])
def read_items_list():
    return list(inventory.values())
```

**Résultat attendu** : `GET /items-list/` → une liste JSON d'items (3 éléments ici).

## 6. Codes de statut

On fixe le code HTTP par défaut avec `status_code` :

**Fichier : `todo_app/main.py`**

```python
from fastapi import status


@app.post("/items/", status_code=status.HTTP_201_CREATED)
def create_item():
    return {"ok": True}
```

**Résultat attendu** : `POST /items/` → `201` avec `{"ok":true}`.

> Pour changer le code **dynamiquement** (selon le résultat), on renvoie une `Response` :
> ```python
> from fastapi import Response
>
> @app.post("/dynamic/", status_code=201)
> def dynamic(response: Response):
>     if condition:
>         response.status_code = 202
>     return {"ok": True}
> ```

## 7. Modèles « extra » (entrées/sorties distinctes)

Il est fréquent d'avoir plusieurs modèles pour une ressource :

```python
class ItemIn(BaseModel):
    name: str
    price: float
    tax: float | None = None


class ItemOut(BaseModel):
    name: str
    price: float
    tax: float | None = None


class ItemDb(BaseModel):
    name: str
    price: float
    tax: float | None = None
    hashed_password: str
```

Chaque route choisit le modèle approprié (`ItemIn` pour l'entrée, `ItemDb` en interne, `ItemOut` pour la sortie). Cela évite les fuites de données.

## Vérifier dans Swagger

Tester dans `/docs` :

- `POST /user/` avec `password` : la réponse ne contient pas `password` ;
- `GET /items/foo/name` : seuls les champs définis sont renvoyés ;
- `GET /items-list/` : liste de trois items ;
- `POST /created/` : `201`.

## Points clés

- `response_model` (ou l'annotation `-> Modèle`) filtre et valide la réponse.
- Cela empêche d'exposer des champs sensibles.
- `response_model_exclude_unset` / `_exclude_none` affinent la sortie.
- `status_code` fixe le code HTTP par défaut.
- Utilisez des modèles distincts pour entrée / interne / sortie.

---

Précédent : [Modèles Pydantic](07-modeles-pydantic.md) | Suivant : [Gestion des erreurs](09-gestion-des-erreurs.md)
