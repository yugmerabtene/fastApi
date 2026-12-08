# Chapitre 10 — Formulaires, fichiers, en-têtes et cookies

## Projet fil rouge — où en est-on ?

```text
todo_app/
└── main.py        ← [MODIFIÉ] formulaires, upload, en-têtes, cookies
```

Tous les codes vont dans **`todo_app/main.py`**. Il faut `python-multipart` (inclus dans `fastapi[standard]`).

---

## Objectifs

- Recevoir des données de formulaire (`Form`).
- Gérer les téléversements de fichiers (`File`, `UploadFile`).
- Lire les en-têtes (`Header`) et les cookies (`Cookie`).

---

## 1. Données de formulaire (`Form`)

Les formulaires HTML (`application/x-www-form-urlencoded` ou `multipart/form-data`) ne sont **pas** du JSON. On utilise `Form` :

**Fichier : `todo_app/main.py`**

```python
from typing import Annotated

from fastapi import FastAPI, Form

app = FastAPI()


@app.post("/login/")
def login(username: Annotated[str, Form()], password: Annotated[str, Form()]):
    return {"username": username}
```

**Résultat attendu** (form-urlencoded `username=bob&password=secret`) :

```json
{"username":"bob"}
```

```bash
curl -X POST http://127.0.0.1:8000/login/ \
  -d "username=bob" -d "password=secret"
```

## 2. Modèles de formulaire

On peut regrouper les champs dans un modèle Pydantic et l'utiliser avec `Form()` :

**Fichier : `todo_app/main.py`**

```python
from pydantic import BaseModel


class FormData(BaseModel):
    username: str
    password: str


@app.post("/login-model/")
def login_model(data: Annotated[FormData, Form()]):
    return data
```

**Résultat attendu** (`username=bob&password=s`) :

```json
{"username":"bob","password":"s"}
```

Tous les champs du modèle sont alors lus depuis le formulaire.

## 3. Téléverser un fichier

### En octets (`bytes`)

**Fichier : `todo_app/main.py`**

```python
from fastapi import File


@app.post("/files/")
async def create_file(file: Annotated[bytes, File()]):
    return {"size": len(file)}
```

**Résultat attendu** : envoi d'un fichier de 5 octets → `{"size":5}`.

### Avec `UploadFile` (recommandé)

`UploadFile` donne accès au nom, au type MIME et à des méthodes async :

**Fichier : `todo_app/main.py`**

```python
from fastapi import UploadFile


@app.post("/uploadfile/")
async def create_upload_file(file: Annotated[UploadFile, File()]):
    content = await file.read()
    return {"filename": file.filename, "content": content.decode()}
```

**Résultat attendu** : fichier `a.txt` contenant `hello` →

```json
{"filename":"a.txt","content":"hello"}
```

Avantages de `UploadFile` :

- utilise un fichier temporaire (mémoire maîtrisée pour les gros fichiers) ;
- expose `filename`, `content_type`, `file` ;
- méthodes `await file.read()`, `await file.write()`, `await file.seek()`.

## 4. Plusieurs fichiers

**Fichier : `todo_app/main.py`**

```python
@app.post("/files-multi/")
async def multi(files: Annotated[list[UploadFile], File()]):
    return {"count": len(files)}
```

**Résultat attendu** : envoi de 2 fichiers → `{"count":2}`.

## 5. En-têtes (`Header`)

**Fichier : `todo_app/main.py`**

```python
from fastapi import Header


@app.get("/headers/")
def read_headers(x_token: Annotated[str | None, Header()] = None):
    return {"x_token": x_token}
```

**Résultat attendu** : avec l'en-tête `x-token: foo` → `{"x_token":"foo"}`.

- Par défaut, FastAPI convertit `x_token` en en-tête **`x-token`** (underscores → tirets).
- Les en-têtes sont **insensibles à la casse**.
- Pour un nom explicite : `Header(alias="X-Custom")`.

## 6. Cookies (`Cookie`)

**Fichier : `todo_app/main.py`**

```python
from fastapi import Cookie


@app.get("/cookies/")
def read_cookie(session: Annotated[str | None, Cookie()] = None):
    return {"session": session}
```

**Résultat attendu** : avec le cookie `session=abc` → `{"session":"abc"}`.

> On peut aussi **définir** un cookie dans la réponse :
> ```python
> from fastapi import Response
>
> @app.get("/set-cookie/")
> def set_cookie(response: Response):
>     response.set_cookie("session", "abc", httponly=True, secure=True, samesite="lax")
>     return {"ok": True}
> ```

## 7. En-têtes de sécurité recommandés

Pour un cookie de session : `httponly=True` (inaccessible au JS), `secure=True` (HTTPS), `samesite="lax"` ou `"strict"`.

## Vérifier dans Swagger

Tester dans `/docs` :

- `POST /login/` avec le corps `application/x-www-form-urlencoded` ;
- `POST /uploadfile/` en choisissant un fichier texte ;
- `GET /headers/` avec l'en-tête `x-token` ;
- `GET /cookies/` : Swagger ne pose pas de cookie facilement, utiliser `curl` ou le navigateur.

## Points clés

- `Form` lit les formulaires ; `File`/`UploadFile` les fichiers.
- `UploadFile` est préféré pour les gros fichiers (streaming, async).
- `Header` / `Cookie` déclarent ces valeurs comme paramètres (avec alias optionnel).
- Les underscores des noms Python deviennent des tirets pour les en-têtes.

---

Précédent : [Gestion des erreurs](09-gestion-des-erreurs.md) | Suivant : [Dépendances](11-dependances.md)
