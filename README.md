# Offline Doc Chat V2

Application self-hosted pour importer un document ou une URL, exécuter l'OCR si nécessaire, indexer localement le contenu, discuter avec le document et générer des résumés avec un LLM offline.

## Ce qui change par rapport au MVP

- authentification JWT
- PostgreSQL à la place de SQLite
- Redis + Celery pour le traitement asynchrone
- worker séparé pour l'ingestion
- citations page par page dans les réponses
- résumé type map-reduce pour documents longs
- meilleure base pour un déploiement GitHub / VPS

## Stack

- Frontend: Next.js 14 + Tailwind CSS
- Backend: FastAPI
- LLM local: Ollama
- Embeddings: Ollama (`nomic-embed-text`)
- Vector DB: Qdrant
- OCR: Tesseract + pdf2image
- DB relationnelle: PostgreSQL
- Queue: Redis + Celery
- Déploiement: Docker Compose

## Lancer le projet

```bash
cp .env.example .env
docker compose up --build
```

## Télécharger les modèles Ollama

Dans un autre terminal:

```bash
docker compose exec ollama ollama pull llama3.1:8b
docker compose exec ollama ollama pull nomic-embed-text
```

## Accès

- Frontend: http://localhost:3000
- API: http://localhost:8000
- API docs: http://localhost:8000/docs
- Healthcheck: http://localhost:8000/health
- Qdrant: http://localhost:6333/dashboard

## Authentification

1. ouvre le frontend
2. crée un compte
3. connecte-toi
4. importe un fichier ou une URL
5. attends que le statut passe à `ready`

## Architecture

```text
frontend ───────▶ backend API ───────▶ PostgreSQL
                      │
                      ├──────────────▶ Redis
                      │                    │
                      │                    └────▶ Celery worker
                      │                               │
                      ├──────────────▶ Qdrant         │
                      └──────────────▶ Ollama ◀───────┘
```

## Endpoints principaux

- `POST /api/auth/register`
- `POST /api/auth/login`
- `GET /api/auth/me`
- `GET /api/documents`
- `POST /api/documents/upload`
- `POST /api/documents/from-url`
- `POST /api/documents/{id}/summarize`
- `POST /api/documents/{id}/chat`

## Déploiement GitHub

```bash
git init
git add .
git commit -m "feat: production-ready offline doc chat v2"
git branch -M main
git remote add origin <VOTRE_REPO_GITHUB>
git push -u origin main
```

## Remarques

- change `JWT_SECRET_KEY` avant la mise en production
- ajoute un reverse proxy HTTPS devant `frontend` et `backend`
- pour de gros volumes, tu peux remplacer Ollama par vLLM et ajouter Alembic pour les migrations
