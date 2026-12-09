# Chapitre 02 — Premiers pas

## Projet fil rouge — où en est-on ?

On crée le projet. À la fin de ce chapitre :

```text
todo_app/
└── main.py        ← [NOUVEAU] notre première application
```

Tous les codes de ce chapitre vont dans **`todo_app/main.py`**. Tous les chapitres suivants **modifieront** ce fichier jusqu'au chapitre 15, où il sera découpé en modules.

---

## Objectifs

- Créer sa première application FastAPI.
- Comprendre la structure `app = FastAPI()`.
- Lancer un serveur de développement.
- Explorer la documentation automatique.

---

## 1. Créer le projet

```bash
mkdir todo_app
cd todo_app
```

Puis créez le fichier `main.py` (section suivante).

## 2. La plus petite application

**Fichier : `todo_app/main.py`** (nouveau)

```python
from fastapi import FastAPI

app = FastAPI()


@app.get("/")
def lire_racine():
    return {"message": "Bonjour le monde"}
```

Décomposons :

- `from fastapi import FastAPI` : importe la classe principale.
- `app = FastAPI()` : crée l'instance de l'application. `app` est le point d'entrée utilisé par le serveur.
- `@app.get("/")` : un **decorator** qui associe la fonction à la route `GET /`.
- La fonction retourne un `dict`, que FastAPI convertit automatiquement en **JSON**.

## 3. Lancer le serveur

Depuis le dossier `todo_app/` :

### Méthode moderne (CLI `fastapi`)

```bash
fastapi dev main.py
```

- Mode **développement** avec rechargement automatique.
- Par défaut sur <http://127.0.0.1:8000>.

Pour la production :

```bash
fastapi run main.py
```

### Méthode classique (Uvicorn)

```bash
uvicorn main:app --reload
```

- `main` = nom du module (`main.py`).
- `app` = nom de l'objet FastAPI dans ce module.
- `--reload` = relance le serveur à chaque modification (développement uniquement).

**Résultat attendu (démarrage)**

```text
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started reloader process ...
INFO:     Application startup complete.
```

## 4. Tester l'API

```bash
curl http://127.0.0.1:8000/
```

**Résultat attendu**

```json
{"message":"Bonjour le monde"}
```

Ou dans un navigateur : ouvrez <http://127.0.0.1:8000/>.

## 5. La documentation automatique

FastAPI génère automatiquement deux interfaces :

- **Swagger UI** : <http://127.0.0.1:8000/docs>
- **ReDoc** : <http://127.0.0.1:8000/redoc>

**Résultat attendu** : la page `/docs` liste la route `GET /`, permet de l'exécuter et affiche le schéma.

Le schéma OpenAPI brut est disponible sur <http://127.0.0.1:8000/openapi.json>.

## 6. Les méthodes HTTP

Le decorator détermine la méthode HTTP. FastAPI fournit un decorator par méthode :

```python
@app.get("/items")        # Lire
@app.post("/items")       # Créer
@app.put("/items/{id}")   # Remplacer
@app.patch("/items/{id}") # Modifier partiellement
@app.delete("/items/{id}")  # Supprimer
```

## 7. Réponse automatique en JSON

Tout objet retourné (dict, list, modèle Pydantic, type simple) passe par la serialization JSON :

**Fichier : `todo_app/main.py`** (ajout à la suite)

```python
@app.get("/liste")
def lire_liste():
    return ["a", "b", "c"]


@app.get("/nombre")
def lire_nombre():
    return 42
```

**Résultats attendus**

```text
GET /liste    -> 200  ["a","b","c"]
GET /nombre   -> 200  42
```

Une chaîne simple serait renvoyée telle quelle (type `text/plain`). Les `dict`, `list`, nombres et modèles Pydantic sont convertis en JSON.

## 8. Convention de nommage

Il est d'usage d'appeler l'instance `app`. Pour un projet plus gros, on organise le code dans plusieurs modules (chapitre 15), mais le point d'entrée utilisé par Uvicorn reste `<module>:app`.

## Vérifier dans Swagger

Ouvrir <http://127.0.0.1:8000/docs>, puis exécuter :

- `GET /` : `{"message":"Bonjour le monde"}` ;
- `GET /liste` : `["a","b","c"]` ;
- `GET /nombre` : `42`.

La page `/docs` doit lister ces routes. Le schéma brut est visible dans
`/openapi.json`.

## Points clés

- `app = FastAPI()` crée l'application.
- Les decorators `@app.get/post/...` définissent les routes.
- `fastapi dev main.py` (ou `uvicorn main:app --reload`) lance le serveur.
- La documentation interactive est générée automatiquement sur `/docs` et `/redoc`.

---

Précédent : [Introduction](01-introduction.md) | Suivant : [Path parameters](03-parametres-de-chemin.md)
