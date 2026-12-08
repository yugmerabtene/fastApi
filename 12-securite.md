# Chapitre 12 — Sécurité (OAuth2, JWT, mots de passe)

## Projet fil rouge — où en est-on ?

```text
todo_app/
├── main.py            ← [MODIFIÉ] routes /token et /users/me
└── security.py        ← [NOUVEAU — recommandé] hachage + JWT + dépendance
```

Pour la lisibilité, tout est montré dans **`todo_app/main.py`**. En pratique, déplacez la partie sécurité dans `security.py` (et `app/security.py` après le chapitre 15).

Dépendances à installer :

```bash
pip install "passlib[bcrypt]" pyjwt
```

---

## Objectifs

- Mettre en place une authentification par **mot de passe + JWT**.
- Hacher les mots de passe avec bcrypt.
- Protéger des routes via une dépendance d'authentification.
- Comprendre les **scopes** OAuth2.

---

## 1. Vue d'ensemble

Le flux classique :

1. Le client envoie `username` / `password` sur `/token`.
2. Le serveur vérifie les identifiants et renvoie un **JWT**.
3. Le client envoie ce token dans `Authorization: Bearer <token>`.
4. Les routes protégées valident le token et identifient l'utilisateur.

## 2. Hacher les mots de passe

On ne stocke **jamais** un mot de passe en clair.

**Fichier : `todo_app/security.py`** (ou `main.py`)

```python
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

hashed = pwd_context.hash("wonderland")        # stocké en base
ok = pwd_context.verify("wonderland", hashed)  # True
```

**Résultat attendu** : `ok` vaut `True`.

> bcrypt limite l'entrée à 72 octets. Pour des phrases longues, on les pré-hache (par ex. SHA-256) avant bcrypt, ou on choisit un autre schéma (argon2).

## 3. Le schéma OAuth2

`OAuth2PasswordBearer` déclare la sécurité et sait extraire le token de l'en-tête `Authorization: Bearer ...` :

**Fichier : `todo_app/security.py`** (ou `main.py`)

```python
from fastapi.security import OAuth2PasswordBearer

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")
```

- `tokenUrl="token"` indique à `/docs` où obtenir un token (bouton *Authorize*).
- Dans une dépendance, `oauth2_scheme` vaut le token ou lève `401` s'il manque.

## 4. Créer et décoder un JWT (PyJWT)

**Fichier : `todo_app/security.py`**

```python
from datetime import datetime, timedelta, timezone

import jwt

SECRET_KEY = "change-me-with-a-long-random-secret-key-please-32b"
ALGORITHM = "HS256"


def create_access_token(data: dict, expires_minutes: int = 15) -> str:
    to_encode = data.copy()
    to_encode["exp"] = datetime.now(timezone.utc) + timedelta(minutes=expires_minutes)
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def decode_token(token: str) -> dict:
    return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
```

> `SECRET_KEY` doit être **long et aléatoire** (≥ 32 octets), stocké dans une variable d'environnement, jamais dans le code source.

## 5. La dépendance d'authentification

**Fichier : `todo_app/security.py`**

```python
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")


def get_current_user(token: Annotated[str, Depends(oauth2_scheme)]):
    cred_exc = HTTPException(
        status_code=401,
        detail="Identifiants invalides",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        if username is None:
            raise cred_exc
    except jwt.PyJWTError:
        raise cred_exc
    user = fake_users.get(username)
    if user is None:
        raise cred_exc
    return user
```

## 6. L'endpoint `/token`

On utilise `OAuth2PasswordRequestForm`, qui attend un formulaire `username` / `password` :

**Fichier : `todo_app/main.py`**

```python
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel

app = FastAPI()


class Token(BaseModel):
    access_token: str
    token_type: str


class User(BaseModel):
    username: str
    hashed_password: str


fake_users = {
    "alice": User(username="alice", hashed_password=pwd_context.hash("wonderland"))
}


def authenticate(username: str, password: str):
    user = fake_users.get(username)
    if user and pwd_context.verify(password, user.hashed_password):
        return user


@app.post("/token")
def login(form: Annotated[OAuth2PasswordRequestForm, Depends()]):
    user = authenticate(form.username, form.password)
    if not user:
        raise HTTPException(
            status_code=401,
            detail="Nom d'utilisateur ou mot de passe incorrect",
            headers={"WWW-Authenticate": "Bearer"},
        )
    token = create_access_token({"sub": user.username})
    return Token(access_token=token, token_type="bearer")
```

**Résultat attendu** (`POST /token` avec `username=alice&password=wonderland`) :

```json
{"access_token":"eyJhbGciOiJIUzI1NiIsInR5c...","token_type":"bearer"}
```

**Résultat attendu** (mauvais mot de passe) : `401` avec `{"detail":"Nom d'utilisateur ou mot de passe incorrect"}`.

## 7. Protéger une route

**Fichier : `todo_app/main.py`**

```python
@app.get("/users/me")
def me(current: Annotated[User, Depends(get_current_user)]):
    return {"username": current.username}
```

**Résultats attendus**

```text
GET /users/me (sans token)                     -> 401
GET /users/me (Bearer <token valide>)          -> 200  {"username":"alice"}
GET /users/me (Bearer token invalide/expiré)   -> 401
```

## 8. Scopes (permissions)

Les **scopes** permettent une autorisation fine :

```python
from fastapi import Security
from fastapi.security import OAuth2PasswordBearer, SecurityScopes

oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="token",
    scopes={"items:read": "Lire les items", "items:write": "Créer/modifier"},
)


def get_current_user(
    security_scopes: SecurityScopes,
    token: Annotated[str, Depends(oauth2_scheme)],
):
    payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    token_scopes = payload.get("scopes", [])
    for scope in security_scopes.scopes:
        if scope not in token_scopes:
            raise HTTPException(
                status_code=403,
                detail="Permissions insuffisantes",
                headers={"WWW-Authenticate": f'Bearer scope="{security_scopes.scope_str}"'},
            )
    return fake_users[payload["sub"]]


@app.get("/items/")
def read_items(
    user: Annotated[User, Security(get_current_user, scopes=["items:read"])]
):
    return {"ok": True}
```

**Résultat attendu** : un token sans le scope `items:read` → `403` ; avec le scope → `200`.

## 9. Bonnes pratiques

- Toujours du **HTTPS** en production.
- Hacher les mots de passe (bcrypt/argon2).
- `SECRET_KEY` en variable d'environnement, jamais commitée.
- Durée de vie des tokens courte, avec rafraîchissement si besoin.
- Utiliser `OAuth2PasswordBearer` + scopes pour la doc interactive.

## Vérifier dans Swagger

1. Exécuter `POST /token` avec `username=alice` et `password=wonderland`.
2. Copier `access_token`.
3. Cliquer sur **Authorize** et coller le token.
4. Exécuter `GET /users/me` : `200`, `{"username":"alice"}`.

Sans token, `GET /users/me` renvoie `401`. Un mot de passe incorrect renvoie
également `401`.

## Points clés

- On hache les mots de passe (bcrypt) et on ne les stocke jamais en clair.
- `OAuth2PasswordBearer` extrait le token `Bearer`.
- Le JWT contient un `sub` (identité) et une `exp` (expiration).
- `get_current_user` protège les routes par `Depends`.
- Les scopes gèrent des permissions fines via `Security`.

---

Précédent : [Dépendances](11-dependances.md) | Suivant : [Middleware et CORS](13-middleware-et-cors.md)
