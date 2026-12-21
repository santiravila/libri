# legre

A reading log. Users keep track of the books they want to read, are reading or have finished, rate them from 1 to 5, and attach notes to each entry.

Books come in two kinds:
- **Public books** form a shared catalog, curated by admins and unique by ISBN.
- **Private books** are created by a user and visible only to them.

## Stack

- **API:** FastAPI, with a layered design per feature: router → service → repository.
- **Persistence:** SQLAlchemy 2 on PostgreSQL 16, with Alembic migrations.
- **Auth:**
  - Opaque bearer tokens; only their SHA-256 hashes are stored, so they can be revoked on logout.
  - Passwords are hashed with Argon2, behind a swappable hashing strategy.
- **Frontend:** a vanilla JS single-page app, served by the API at `/app`.

## Project layout

```
app/
  usuarios/ sesiones/ libros/ bitacoras/ apuntes/ admin/   # one package per feature
  core/       # settings, exceptions, hashing strategy
  infra/      # engine, session, declarative base
  scripts/    # one-off admin scripts
alembic/      # migrations
db/init/      # Postgres init script (creates the application role)
frontend/     # SPA served at /app
tests/        # unit and API tests (see tests/README.md)
```

Each feature package has the same files: `router.py`, `service.py`, `repository.py`, `models.py`, `schema.py` and `dependencies.py`. Services receive their collaborators through FastAPI's dependency injection, which is also what makes each layer testable on its own.

## Database roles

The database uses two roles, so the running API never has more privileges than it needs:

| Role | Used by | Privileges | Env var |
|---|---|---|---|
| Owner (`POSTGRES_USER`) | Alembic migrations | Owns the schema (DDL) | `MIGRATION_DATABASE_URL` |
| Application (`APP_DB_USER`) | The running API | Data only: `SELECT`/`INSERT`/`UPDATE`/`DELETE` | `DATABASE_URL` |

`db/init/01-app-role.sh` creates the application role and its grants. It runs **only when the `pgdata` volume is first created**.

## Running it

### 1. Configure

```bash
cp .env.example .env    # then change the passwords
```

### 2. Start with Docker Compose

```bash
docker compose up -d --build
docker compose run --rm api alembic upgrade head    # create or upgrade the schema (owner role)
```

- API: <http://localhost:8000>, with interactive docs at <http://localhost:8000/docs>
- Frontend: <http://localhost:8000/app>
- Postgres is exposed on host port **5433**.

### Or: API on your machine, database in Docker

```bash
docker compose up -d db
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload
```

This reads `.env`, whose example URLs already point at `localhost:5433`.

### Making the first admin

Admins create public books and can promote other users. To promote the first one, register normally and then run:

```bash
docker compose run --rm api python -m app.scripts.promote_admin <email>
```

## Tests

```bash
pip install -r requirements-dev.txt
pytest
```

You don't need a database or a `.env` file. See [tests/README.md](tests/README.md) for the layers, layout and conventions.
