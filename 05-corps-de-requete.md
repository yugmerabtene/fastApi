# Chapitre 05 — Request body

## Projet fil rouge — où en est-on ?

```text
todo_app/
└── main.py        ← [MODIFIÉ] on ajoute des modèles Pydantic et un POST
```

Tous les codes vont dans **`todo_app/main.py`**.

---

## Objectifs

- Comprendre ce qu'est un request body.
- Définir des modèles de données avec Pydantic.
- Combiner path, query et request body dans une même fonction.
- Utiliser la validation et la serialization automatiques.

---

## 1. Qu'est-ce qu'un request body ?

Le **request body** est la donnée envoyée par le client, généralement en **JSON** avec `POST`, `PUT` ou `PATCH`. Contrairement aux path/query parameters, il n'apparaît pas dans l'URL.

```http
POST /items/
Content-Type: application/json

{
  "nom": "Clavier",
  "description": "Mécanique",
  "prix": 49.9,
  "taxe": 5.0
}
```

## 2. Définir un modèle Pydantic

On décrit le request body avec une classe héritant de `BaseModel` :

**Fichier : `todo_app/main.py`**

```python
from pydantic import BaseModel


class Item(BaseModel):
    nom: str
    description: str | None = None
    prix: float
    taxe: float | None = None


@app.post("/items/")
def creer_item(item: Item):
    return item
```

- `nom`, `prix` sont **requis** (pas de défaut).
- `description`, `taxe` sont **optionnels**.
- FastAPI lit le JSON, le valide, instancie `Item` et le passe à la fonction.

**Résultat attendu** avec le JSON ci-dessus :

```json
{"nom":"Clavier","description":"Mécanique","prix":49.9,"taxe":5.0}
```

## 3. Validation automatique

Si le request body est invalide (champ manquant, mauvais type), FastAPI renvoie une **erreur 422** détaillée :

**Résultat attendu** pour `POST /items/` avec `{"description":"x","prix":1.0}` (champ `nom` manquant) :

```json
{
  "detail": [
    {
      "type": "missing",
      "loc": ["body", "nom"],
      "msg": "Field required",
      "input": {"description": "x", "prix": 1.0}
    }
  ]
}
```

Aucun code de validation à écrire manuellement.

## 4. Modifier les données reçues

La fonction reçoit une instance de `Item`. On peut la manipuler puis retourner un objet enrichi :

**Fichier : `todo_app/main.py`** (remplacer la fonction précédente)

```python
@app.post("/items/")
def creer_item(item: Item):
    item_dict = item.model_dump()  # Pydantic v2
    if item.taxe is not None:
        item_dict["prix_avec_taxe"] = item.prix + item.taxe
    return item_dict
```

**Résultat attendu** :

```json
{"nom":"Clavier","description":"Mécanique","prix":49.9,"taxe":5.0,"prix_avec_taxe":54.9}
```

> Pydantic v2 : `item.model_dump()` (dict) et `item.model_dump_json()`.
> Pydantic v1 : `item.dict()` et `item.json()`.

## 5. Request body + path + query ensemble

FastAPI distingue automatiquement chaque partie **selon le type** :

**Fichier : `todo_app/main.py`**

```python
@app.put("/items/{item_id}")
def maj_item(item_id: int, item: Item, q: str | None = None):
    resultat = {"item_id": item_id, **item.model_dump()}
    if q:
        resultat["q"] = q
    return resultat
```

**Résultat attendu** : `PUT /items/7?q=ok` avec `{"nom":"Souris","prix":19.0}` →

```json
{"item_id":7,"nom":"Souris","description":null,"prix":19.0,"taxe":null,"q":"ok"}
```

- `item_id` : présent dans le path → **path parameter**.
- `item: Item` : type Pydantic → **request body**.
- `q` : type simple (`str`) absent du path → **query parameter**.

La règle :

| Type de l'argument | Rôle |
|--------------------|------|
| Type simple + présent dans le path | **Path parameter** |
| Type simple + absent du path | **Query parameter** |
| Type `BaseModel`/Pydantic | **Request body** |

## 6. Request body sans modèle (type simple)

On peut aussi envoyer un request body simple avec `Body` :

**Fichier : `todo_app/main.py`** (penser à `from fastapi import Body`)

```python
from fastapi import Body


@app.post("/echelle")
def echelle(importance: int = Body(..., embed=True)):
    return {"importance": importance}
```

**Résultat attendu** avec `{"importance":3}` → `{"importance":3}`.

Le client envoie `{"importance": 3}`. `Body(...)` indique que c'est un request body (et `...` qu'il est requis) ; `embed=True` demande à FastAPI d'envelopper la valeur dans un objet sous la clé `importance`.

> Sans `embed=True`, un **unique** paramètre `Body` attend directement la valeur brute : le client enverrait alors simplement `3` (et non `{"importance": 3}`).

## 7. Exemple complet du projet fil rouge

**Fichier : `todo_app/main.py`** (ajout : notre première ressource « Tâche »)

```python
class Tache(BaseModel):
    titre: str
    description: str | None = None
    faite: bool = False


taches: list[Tache] = []


@app.post("/taches/", status_code=201)
def creer_tache(tache: Tache):
    taches.append(tache)
    return tache


@app.get("/taches/")
def lister_taches():
    return taches
```

**Résultats attendus**

```text
POST /taches/  {"titre":"Apprendre FastAPI"}
  -> 201  {"titre":"Apprendre FastAPI","description":null,"faite":false}

GET /taches/
  -> 200  [{"titre":"Apprendre FastAPI","description":null,"faite":false}]
```

## Vérifier dans Swagger

Tester dans `/docs` :

- `POST /items/` avec `{"nom":"Clavier","description":"Mécanique","prix":49.9,"taxe":5.0}` : `200`, prix avec taxe `54.9` ;
- `POST /items/` sans `nom` : `422` ;
- `PUT /items/7?q=ok` avec `{"nom":"Souris","prix":19.0}` : `200` ;
- `POST /echelle` avec `{"importance":3}` : `{"importance":3}` ;
- `POST /taches/` avec `{"titre":"Apprendre FastAPI"}` : `201`.

## Points clés

- Le **request body** = données JSON envoyées (POST/PUT/PATCH), décrites par un modèle Pydantic.
- Un modèle `BaseModel` est automatiquement lu, validé et converti par serialization.
- Les champs sans valeur par défaut sont **requis**.
- FastAPI sépare path / query / request body selon les **types** et le **path**.
- Les erreurs de validation renvoient un **422** explicite.

---

Précédent : [Query parameters](04-parametres-de-requete.md) | Suivant : [Validations avancées](06-validations-avancees.md)
