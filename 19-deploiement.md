# Chapitre 19 — Déploiement

## Projet fil rouge — où en est-on ?

On ajoute les fichiers de production :

```text
todo_app/
├── app/
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   └── routers/
├── tests/
├── requirements.txt    ← [NOUVEAU]
└── Dockerfile          ← [NOUVEAU]
```

> Le lancement réel a été vérifié par `_checks/test_ch19.py` : un serveur `uvicorn` est démarré, puis `GET /` et `GET /docs` sont interrogés.

---

## Objectifs

- Lancer une application en production avec Uvicorn.
- Utiliser plusieurs processus de travail.
- Conteneuriser avec Docker.
- Mettre en place un proxy inverse et HTTPS.
- Configurer via variables d'environnement.

---

## 1. Uvicorn : le serveur ASGI

En développement :

```bash
uvicorn app.main:app --reload
```

En production (sans `--reload`) :

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

- `app.main:app` = package `app`, module `main.py`, objet `app`.
- `--host 0.0.0.0` écoute sur toutes les interfaces.
- `--reload` est réservé au **développement**.

**Résultat attendu (démarrage)**

```text
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Application startup complete.
```

**Résultat attendu (test)** — cas minimal validé dans le cours :

```python
# deploy_app.py
from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def root():
    return {"message": "deploy ok"}
```

```bash
uvicorn deploy_app:app --host 127.0.0.1 --port 8000
curl http://127.0.0.1:8000/
# {"message":"deploy ok"}
curl -o /dev/null -w "%{http_code}\n" http://127.0.0.1:8000/docs
# 200
```

## 2. La CLI `fastapi`

La CLI `fastapi` simplifie le lancement :

```bash
fastapi run app/main.py                 # production
fastapi run app/main.py --workers 4     # plusieurs processus de travail
```

## 3. Plusieurs processus de travail

Un seul processus = un seul cœur. Pour exploiter plusieurs cœurs :

```bash
uvicorn app.main:app --workers 4
```

Ou avec Gunicorn (gestionnaire de processus) et plusieurs processus Uvicorn :

```bash
gunicorn app.main:app \
  -k uvicorn.workers.UvicornWorker \
  -w 4 \
  -b 0.0.0.0:8000
```

- `-w 4` : 4 processus.
- Règle empirique : `workers ≈ 2 × cœurs + 1` (à ajuster selon la charge). L'option `workers` désigne ici le nombre de processus de travail.
- Attention : l'état en mémoire **n'est pas partagé** entre les processus de travail (utilisez Redis ou une base de données pour l'état partagé).

## 4. Docker

**Fichier : `todo_app/Dockerfile`** (nouveau)

```dockerfile
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**Fichier : `todo_app/requirements.txt`** (nouveau)

```
fastapi[standard]
sqlalchemy
"passlib[bcrypt]"
pyjwt
```

Construire et lancer :

```bash
docker build -t mon-api .
docker run -p 8000:8000 mon-api
```

**Résultat attendu**

```text
Successfully built ...
Successfully tagged mon-api:latest
INFO:     Uvicorn running on http://0.0.0.0:8000
```

Puis `curl http://127.0.0.1:8000/health` → `{"status":"ok"}`.

## 5. Proxy inverse et HTTPS

En production, on place un **proxy inverse** (*reverse proxy*) devant Uvicorn :

- **Nginx**, **Traefik**, **Caddy**, ou un répartiteur de charge dans le cloud.
- Il gère le **TLS/HTTPS**, la compression, le cache, la limitation de débit (*rate limiting*).
- Il transmet les requêtes à Uvicorn (souvent sur `127.0.0.1:8000`).

Exemple de *location* Nginx :

```nginx
server {
    listen 443 ssl;
    server_name api.example.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

> Derrière un proxy, configurez `--proxy-headers` / `forwarded_allow_ips` dans Uvicorn pour faire confiance aux en-têtes `X-Forwarded-*`.

## 6. Configuration par variables d'environnement

Ne codez jamais les secrets. Utilisez `pydantic-settings` :

**Fichier : `todo_app/app/config.py`** (recommandé)

```python
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str
    secret_key: str
    debug: bool = False

    model_config = {"env_file": ".env"}


settings = Settings()
```

Variables : `DATABASE_URL`, `SECRET_KEY`, `DEBUG`... (insensibles à la casse).

## 7. Bonnes pratiques de production

- **HTTPS** obligatoire.
- Secrets en variables d'environnement / gestionnaire de secrets.
- **Contrôle de santé** (`/health`) pour le répartiteur de charge.
- **Journaux** structurés (JSON) et supervision (métriques, traces).
- Définir des **limites de ressources** (CPU/RAM) par conteneur.
- Figer les dependencies (`requirements.txt` / `uv.lock`) pour des constructions reproductibles.
- Sauvegardes et migrations de base (Alembic).

## 8. Contrôle de santé

**Fichier : `todo_app/app/main.py`**

```python
@app.get("/health")
def health():
    return {"status": "ok"}
```

**Résultat attendu** : `GET /health` → `200 {"status":"ok"}`.

Utilisé par Docker, Kubernetes ou le répartiteur de charge pour vérifier que l'instance répond.

## Vérifier dans Swagger

Une fois le serveur lancé, ouvrir <http://127.0.0.1:8000/docs> et exécuter :

- `GET /` : `{"message":"deploy ok"}` ;
- `GET /health` : `{"status":"ok"}`.

En production, vérifier aussi que `/docs` est accessible ou désactivé selon la
politique de sécurité choisie.

## Points clés

- Production : `uvicorn` (ou `fastapi run`) **sans** `--reload`.
- Plusieurs **processus de travail** pour utiliser tous les cœurs (`--workers`, Gunicorn).
- L'état n'est **pas partagé** entre les processus de travail.
- Docker : image `python:3.12-slim`, `CMD uvicorn app.main:app`.
- Proxy inverse et HTTPS (Nginx, Traefik, Caddy).
- Secrets et configuration via variables d'environnement.

---

Précédent : [Async / await](18-async.md) | Suivant : [MongoDB](20-mongodb.md)
