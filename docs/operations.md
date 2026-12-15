# Operations

How to set up, run and look after the quiz game. The normal way to run it is with Docker Compose: one container for the app and one for the Postgres database.

## What runs

| Service | Image | What it does |
|---|---|---|
| `app` | built from our `Dockerfile` (`python:3.12-slim`) | FastAPI quiz, started with `uvicorn app.main:app` on port 8000 |
| `db` | `postgres:17` | stores the scores |

The highscore is saved in Postgres, inside the named volume `scores`. Games that are still running are only kept in memory, so they are lost when the app restarts.

```
team-07/
├── app/
│   ├── main.py        routes and game state
│   ├── quiz.py        questions and answer checking
│   ├── storage.py     saves scores in Postgres
│   ├── templates/     HTML pages
│   └── static/        style.css
├── docs/
├── compose.yaml
├── Dockerfile
├── .dockerignore
├── .env.example
└── requirements.txt
```

## Prerequisites

- Git
- Docker with Docker Compose (we used Docker Desktop with WSL on Windows)
- A Docker Hub account, only if you want to push the image

## Setup

```bash
git clone git@github.com:mudt-cm104-2026-winter/team-07.git
cd team-07
cp .env.example .env
```

Open `.env` and set a real password:

```
POSTGRES_PASSWORD=<your-password>
```

Use only letters, digits and `-`. The password is also part of `DATABASE_URL`, so other characters can break the URL. `.env` is in `.gitignore` and must never be committed. `.env.example` only shows which values are needed.

The Python packages (`fastapi`, `uvicorn`, `jinja2`, `python-multipart`, `psycopg[binary]`) are pinned in `requirements.txt` and get installed while the image is built, so you do not need to install them yourself.

## Run it

```bash
docker compose up -d --build
docker compose ps
```

Both `app` and `db` should be `running`. Then open http://localhost:8080.

Port 8080 on the laptop goes to port 8000 in the `app` container. The app finds the database through `DATABASE_URL`, which `compose.yaml` builds from the password in `.env`:

```yaml
DATABASE_URL: postgresql://quiz:${POSTGRES_PASSWORD}@db:5432/quiz
```

`db` is the name of the database service. `depends_on` starts `db` before `app`.

## Everyday commands

| What | Command |
|---|---|
| start (and rebuild after code changes) | `docker compose up -d --build` |
| status | `docker compose ps` |
| logs of the app | `docker compose logs app --tail 30` |
| stop, keep the data | `docker compose down` |
| stop and delete the database | `docker compose down -v` |

`docker compose down` removes the containers but keeps the volume `scores`, so the highscore is still there after the next `up`. Only `down -v` deletes it.

To check that the data survives: play a game, run `docker compose down`, then `docker compose up -d`, and reload the page. The highscore should still be there.

## Deployment

We did not host the app on a server. It runs on our own laptops with Docker Compose, as above.

The image is shared on Docker Hub, so it can be started without the source code:

```bash
docker run -d --name things -p 8080:8000 pierrmon/team-07:v1
```

This single container has no database, so the highscore needs the Compose setup.

## Troubleshooting

| What you see | Where to look | What it was for us |
|---|---|---|
| `Internal Server Error` in the browser | `docker compose logs app --tail 30`, last line | a typo in `storage.py` (`defaulst=0` instead of `default=0`) |
| `pull access denied for postegr` | the `image:` line in `compose.yaml` | a typo in the image name, it has to be `postgres:17` |
| `services.volumes.scores` error from `docker compose config` | indentation in `compose.yaml` | the top-level `volumes:` was indented under `services:` |
| `password authentication failed` | was the password changed? | Postgres keeps the password it was first created with, see below |

`docker compose config --quiet` checks `compose.yaml` before starting anything. No output means the file is fine.

## Lessons learned

**Read the last line of the log.** When the page only said `Internal Server Error`, the browser gave us nothing to work with. `docker compose logs app` showed the full Python error, and the last line pointed straight at line 129 of `storage.py`.

**YAML indentation matters.** There are two `volumes:` in `compose.yaml`. The one under `db:` says which volume the database uses. The one at the very left declares the volume. When the second one was indented, Compose read it as a service called `volumes`.

**Keep the password out of `compose.yaml`.** Our first version had the password written out in `compose.yaml`, which would have put it on GitHub. Now it only comes from `.env`. To test before `.env` existed, we set it in the terminal with `export POSTGRES_PASSWORD=...`.

**Postgres keeps its first password.** The database is created the first time the volume is empty. Changing `POSTGRES_PASSWORD` later does not change the password inside the database. For our test data we reset it with `docker compose down -v`, which also deletes all scores.

**Running without Docker needs a database now.** Since `storage.py` uses Postgres, `uvicorn app.main:app --reload` on its own crashes at the first page with a missing `DATABASE_URL`. Compose is the way to run it.
