# Chapitre 10 — Formulaires, fichiers, en-têtes et cookies

## Projet fil rouge — où en est-on ?

```text
todo_app/
└── main.py        ← [MODIFIÉ] formulaires, envoi de fichiers, en-têtes, cookies
```

Tous les codes vont dans **`todo_app/main.py`**. Il faut `python-multipart` (inclus dans `fastapi[standard]`).

Les vérifications de ce chapitre se font dans **Swagger UI**, à l'adresse
<http://127.0.0.1:8000/docs>. Pour chaque route : déplier la route, cliquer sur
**Try it out**, remplir les champs, puis cliquer sur **Execute**. Sans le clic
sur **Try it out**, les champs restent en lecture seule. La procédure détaillée
pour les fichiers est rappelée dans le
[guide VSCode et Swagger](00-guide-vscode-swagger.md#envoyer-un-fichier-depuis-swagger).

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

Dans Swagger UI : ouvrir `/docs`, déplier `POST /login/`, cliquer sur
**Try it out**, remplir `username` et `password`, puis cliquer sur **Execute**.
Swagger construit lui-même le corps `application/x-www-form-urlencoded` ; il n'y
a pas de JSON à saisir.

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

Dans Swagger UI : déplier `POST /login-model/`, cliquer sur **Try it out**,
remplir `username` et `password`, puis cliquer sur **Execute**. Le formulaire
est envoyé en `multipart/form-data`.

## 3. Téléverser un fichier

### Téléverser depuis Swagger UI

1. Lancer le serveur avec `fastapi dev main.py`.
2. Ouvrir <http://127.0.0.1:8000/docs>.
3. Déplier `POST /files/` ou `POST /uploadfile/`.
4. Cliquer sur **Try it out**.
5. Dans le champ `file`, cliquer sur **Choose file** (ou **Choisir un fichier**
   selon la langue du navigateur).
6. Sélectionner un fichier préparé à l'avance. Par exemple, dans VSCode, créer
   `a.txt` dans le dossier `todo_app/`, écrire `hello`, enregistrer, puis
   sélectionner ce fichier dans la boîte de dialogue.
7. Cliquer sur **Execute**.
8. Lire le code `200` et le corps JSON dans la section **Response**.

Swagger construit automatiquement une requête `multipart/form-data` : il ne faut
pas saisir de JSON et il ne faut pas ajouter l'en-tête `Content-Type` à la main.

Si le champ `file` n'apparaît pas, vérifier que `python-multipart` est installé
et que le serveur a bien rechargé `main.py`.

### En octets (`bytes`)

**Fichier : `todo_app/main.py`**

```python
from fastapi import File


@app.post("/files/")
async def create_file(file: Annotated[bytes, File()]):
    return {"size": len(file)}
```

**Résultat attendu** : avec `a.txt` contenant `hello` (5 octets) → `{"size":5}`.

### Avec `UploadFile` (recommandé)

`UploadFile` donne accès au nom, au type MIME et à des méthodes asynchrones :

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

Dans Swagger UI, sélectionner ce même `a.txt` avec **Choose file**, puis cliquer
sur **Execute**. Le nom et le contenu affichés dans la réponse correspondent au
fichier choisi.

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

Dans Swagger UI : cliquer sur **Try it out**, puis sur **Add item** (ou
**Ajouter un élément**) pour ajouter un deuxième champ, choisir un fichier dans
chaque champ, puis cliquer sur **Execute**.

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

1. Lancer le serveur avec `fastapi dev main.py`.
2. Ouvrir <http://127.0.0.1:8000/docs>.
3. Pour `POST /login/` et `POST /login-model/` : cliquer sur **Try it out**,
   remplir `username` et `password`, puis cliquer sur **Execute**.
4. Pour `POST /files/` et `POST /uploadfile/` : cliquer sur **Try it out**,
   cliquer sur **Choose file**, sélectionner `a.txt`, puis cliquer sur
   **Execute**.
5. Pour `POST /files-multi/` : cliquer sur **Try it out**, ajouter deux champs
   avec **Add item**, choisir deux fichiers, puis cliquer sur **Execute**.
6. Pour `GET /headers/` : cliquer sur **Try it out**, saisir `foo` dans le champ
   `x-token`, puis cliquer sur **Execute**.
7. Pour `GET /cookies/`, Swagger ne permet pas de poser un cookie simplement.
   Utiliser `curl` ou le navigateur :

```bash
curl -b "session=abc" http://127.0.0.1:8000/cookies/
```

Pour les en-têtes, la commande équivalente est :

```bash
curl -H "x-token: foo" http://127.0.0.1:8000/headers/
```

## Points clés

- `Form` lit les formulaires ; `File`/`UploadFile` les fichiers.
- Dans Swagger UI, cliquer sur **Try it out**, puis sur **Choose file** pour
  sélectionner un fichier avant **Execute**.
- `UploadFile` est préféré pour les gros fichiers (lecture progressive, asynchrone).
- `Header` / `Cookie` déclarent ces valeurs comme paramètres (avec alias optionnel).
- Les underscores des noms Python deviennent des tirets pour les en-têtes.

---

Précédent : [Gestion des erreurs](09-gestion-des-erreurs.md) | Suivant : [Dependencies](11-dependances.md)
