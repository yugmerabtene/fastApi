# Chapitre 03 — Paramètres de chemin

## Projet fil rouge — où en est-on ?

```text
todo_app/
└── main.py        ← [MODIFIÉ] on ajoute des routes à paramètres de chemin
```

Tous les codes vont dans **`todo_app/main.py`** (à ajouter à la suite du code existant).

---

## Objectifs

- Déclarer des paramètres de chemin (path parameters).
- Utiliser les types Python pour la validation automatique.
- Comprendre l'ordre de déclaration des routes.
- Découvrir les valeurs prédéfinies avec `Enum`.

---

## 1. Paramètre de chemin simple

Un **paramètre de chemin** fait partie de l'URL. On le déclare entre accolades dans la route et comme argument de la fonction :

**Fichier : `todo_app/main.py`**

```python
@app.get("/items/{item_id}")
def lire_item(item_id):
    return {"item_id": item_id}
```

Appel : `GET /items/42`.
**Résultat attendu** → `{"item_id":"42"}` (une **chaîne**, car aucun type n'est annoté).

> Attention : sans type annoté, `item_id` est une **chaîne**.

## 2. Typer les paramètres

Le grand avantage de FastAPI : les **annotations de type** servent à la validation.

**Fichier : `todo_app/main.py`** (on ajoute le type `int`)

```python
@app.get("/items/{item_id}")
def lire_item(item_id: int):
    return {"item_id": item_id}
```

**Résultats attendus**

```text
GET /items/42   -> 200  {"item_id":42}          (un entier)
GET /items/foo  -> 422  erreur de validation automatique
```

Le corps de la 422 :

```json
{
  "detail": [
    {
      "type": "int_parsing",
      "loc": ["path", "item_id"],
      "msg": "Input should be a valid integer, unable to parse string as an integer",
      "input": "foo"
    }
  ]
}
```

La conversion et la validation sont **automatiques**. La documentation est aussi mise à jour pour indiquer le type attendu.

## 3. Types courants

```python
@app.get("/items/{item_id}")
def lire(item_id: int): ...

@app.get("/users/{user_name}")
def utilisateur(user_name: str): ...

@app.get("/scores/{score}")
def score(score: float): ...

@app.get("/flags/{actif}")
def actif(actif: bool): ...
```

## 4. Ordre de déclaration des routes

Les routes sont évaluées **dans l'ordre de déclaration**. Une route dynamique peut « avaler » une route fixe déclarée après elle.

**Fichier : `todo_app/main.py`**

```python
@app.get("/users/me")
def lire_moi():
    return {"user": "moi"}


@app.get("/users/{user_id}")
def lire_user(user_id: str):
    return {"user_id": user_id}
```

**Résultat attendu** : `GET /users/me` → `{"user":"moi"}` car `/users/me` est déclarée **avant** `/users/{user_id}`.

Si on inverse l'ordre, `/users/me` serait capturé par `{user_id}` (qui vaudrait `"me"`). **Règle : déclarez les routes fixes avant les routes dynamiques.**

## 5. Valeurs prédéfinies avec `Enum`

Pour restreindre un paramètre à un ensemble de valeurs :

**Fichier : `todo_app/main.py`**

```python
from enum import Enum


class ModeleNom(str, Enum):
    alexnet = "alexnet"
    resnet = "resnet"
    lenet = "lenet"


@app.get("/modeles/{nom_modele}")
def lire_modele(nom_modele: ModeleNom):
    if nom_modele is ModeleNom.alexnet:
        return {"nom_modele": nom_modele, "message": "Bon choix !"}
    return {"nom_modele": nom_modele}
```

**Résultats attendus**

```text
GET /modeles/alexnet  -> 200  {"nom_modele":"alexnet","message":"Bon choix !"}
GET /modeles/resnet   -> 200  {"nom_modele":"resnet"}
GET /modeles/vgg      -> 422  (valeur hors de l'Enum)
```

La documentation affiche une **liste déroulante** avec les valeurs possibles. On hérite de `str` pour que la valeur soit sérialisée comme une chaîne dans le JSON et le schéma.

## 6. Paramètre de chemin contenant un chemin (`:path`)

Par défaut, un paramètre ne capture pas les `/`. Pour capturer un chemin complet :

**Fichier : `todo_app/main.py`**

```python
@app.get("/fichiers/{chemin:path}")
def lire_fichier(chemin: str):
    return {"chemin": chemin}
```

**Résultat attendu** : `GET /fichiers/a/b/c.txt` → `{"chemin":"a/b/c.txt"}`.

## Vérifier dans Swagger

Tester dans `/docs` :

- `GET /items/42` : `200`, `{"item_id":42}` ;
- `GET /items/foo` : `422` ;
- `GET /users/me` : `{"user":"moi"}` ;
- `GET /modeles/alexnet` : message de bon choix ;
- `GET /fichiers/a/b/c.txt` : `{"chemin":"a/b/c.txt"}`.

## Points clés

- Un paramètre de chemin se déclare `{nom}` dans la route + argument de la fonction.
- Les **types** assurent conversion et validation automatiques (422 en cas d'erreur).
- Déclarez les routes **fixes avant** les routes dynamiques.
- `Enum` limite les valeurs possibles et enrichit la doc.
- `{param:path}` capture les `/`.

---

Précédent : [Premiers pas](02-premiers-pas.md) | Suivant : [Paramètres de requête](04-parametres-de-requete.md)
