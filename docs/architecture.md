# Architecture

How the quiz game is built and how its parts work together.

## Overview

The quiz is a server-rendered web app. The browser only shows HTML pages and sends forms. All the logic runs in Python on the server, and the scores are saved in a Postgres database.

```
Browser  ──HTTP──►  app (FastAPI, port 8000)  ──SQL──►  db (Postgres 17)
   ▲                   │                                     │
   └──── HTML page ────┘                              volume "scores"
```

With Docker Compose, `app` and `db` run in two containers. The browser reaches the app on http://localhost:8080, which Compose forwards to port 8000 in the `app` container.

There is no JavaScript. Every button is a small HTML form that sends a POST request to a route.

## Components

| Part | File(s) | What it does |
|---|---|---|
| Routes and game state | `app/main.py` | receives every request, keeps track of running games, decides which page comes next |
| Quiz logic | `app/quiz.py` | holds the questions, shuffles them and checks answers |
| Storage | `app/storage.py` | saves scores in Postgres and returns the highscore |
| Pages | `app/templates/*.html` | Jinja templates for the start, question and result page |
| Styling | `app/static/style.css` | one shared stylesheet for all pages |
| Database | `db` service in `compose.yaml` | Postgres 17, data kept in the named volume `scores` |

`main.py` never touches the questions or the database directly. It only calls these five functions:

| Called from `main.py` | Defined in | Returns |
|---|---|---|
| `quiz.get_questions()` | `quiz.py` | all questions, in random order |
| `quiz.shuffled_options(item)` | `quiz.py` | the four options of one question, in random order |
| `quiz.is_correct(item, choice)` | `quiz.py` | `True` or `False` |
| `storage.save_score(score)` | `storage.py` | stores the score, returns the current highscore |
| `storage.get_high_score()` | `storage.py` | the highest score so far, or `0` |

Because of this split, `storage.py` could change from a JSON file to Postgres without any change in `main.py`.

## Folder structure

```
team-07/
├── app/
│   ├── __init__.py        makes app/ a package, so "from . import quiz, storage" works
│   ├── main.py            FastAPI app and all routes
│   ├── quiz.py            questions and answer checking
│   ├── storage.py         Postgres storage
│   ├── templates/
│   │   ├── index.html     start page
│   │   ├── question.html  question page, before and after answering
│   │   └── result.html    final score and highscore
│   └── static/
│       └── style.css
├── docs/                  container.md, operations.md, architecture.md
├── compose.yaml           app + db services, volume "scores"
├── Dockerfile             builds the app image from python:3.12-slim
├── .dockerignore
├── .env.example           names of the values that go into .env
└── requirements.txt       pinned Python packages
```

`quiz.py` also still contains the terminal version of the game (`main()`, `read_input()` and so on). It only runs with `python quiz.py`, because it sits under `if __name__ == "__main__":`. The web app does not use it.

## Routes

| Route | Method | Function | What happens |
|---|---|---|---|
| `/` | GET | `home` | shows `index.html` with the highscore |
| `/start` | POST | `start_game` | creates a new game, redirects to its first question |
| `/game/{game_id}` | GET | `show_question` | shows `question.html` for the current question |
| `/game/{game_id}/answer` | POST | `answer` | checks the tapped option, stores the feedback |
| `/game/{game_id}/next` | POST | `next_question` | moves on, or ends the game and saves the score |
| `/game/{game_id}/result` | GET | `result` | shows `result.html` with score and highscore |

Every POST route answers with a redirect (status `303`) to a GET route. This way a page reload never sends the same answer twice.

## Game state

Running games live in a dictionary in `main.py`:

```python
games = {
    "a1b2c3...": {
        "questions": [...],      # from quiz.get_questions()
        "options": [...],        # button order of the current question
        "index": 0,              # which question the player is on
        "score": 0,
        "feedback": None,        # None until the current question is answered
        "finished": False,
    }
}
```

The key is a random ID from `uuid.uuid4().hex`, and it is part of every game URL. `find_game()` looks it up and returns `404` if it does not exist.

This dictionary is only in memory. Games in progress are lost when the app restarts, but the scores are not, because they are in the database.

## How data flows through one game

```
index.html ──POST /start──► start_game
                              quiz.get_questions(), quiz.shuffled_options()
                              new entry in games
           ◄──303 /game/{id}──

question.html ──POST /answer (choice="Paris")──► answer
                              quiz.is_correct() → score + 1, feedback saved
              ◄──303 /game/{id}── (same page, now shows Correct!/Wrong)

question.html ──POST /next──► next_question
                              more questions? → 303 /game/{id}
                              last question?  → storage.save_score()
              ◄──303 /game/{id}/result──

result.html   ◄── result: score + storage.get_high_score()
```

Some details:

- Each option button sends its own text as `choice`, for example `choice=Paris`. `quiz.is_correct()` compares that text with the `"answer"` of the question.
- The options are shuffled once per question and stored in `game["options"]`, so the buttons keep their order when the page reloads after answering.
- `answer` only counts the first answer for each question. `next_question` does nothing until the question is answered, and only saves the score once.

## Storage and database

`storage.py` is the Postgres version from the course (Session 07), plus our two functions:

```python
def save_score(new_score):
    add_entry(score=new_score)
    return get_high_score()


def get_high_score():
    return max((entry["score"] for entry in all_entries()), default=0)
```

Each finished game becomes one row in the table `entries`, with the data stored as JSON: `{"score": 3}`. The highscore is the biggest `score` of all rows.

`storage.py` connects with the address in the environment variable `DATABASE_URL`. In `compose.yaml` it is:

```
postgresql://quiz:${POSTGRES_PASSWORD}@db:5432/quiz
```

`db` is the name of the database service, so the app container finds Postgres by that name. The password comes from `.env`.

The database files are in the named volume `scores`. `docker compose down` removes the containers but keeps the volume, so the highscore survives a restart.

## Libraries

| Library | Version | Used for |
|---|---|---|
| FastAPI | 0.162.0 | routes, form data (`Form`), redirects, serving `static/` |
| uvicorn | 0.54.0 | the web server that runs the FastAPI app |
| Jinja2 | 3.1.6 | filling the HTML templates (`{{ }}`, `{% if %}`, `{% for %}`) |
| python-multipart | 0.0.33 | needed by FastAPI to read HTML form data |
| psycopg[binary] | 3.3.9 | talking to Postgres from `storage.py` |

From the Python standard library: `random` (shuffling in `quiz.py`), `uuid` (game IDs) and `pathlib` (finding `templates/` and `static/`).

Outside the code we use Docker and Docker Compose to run the app and database, Docker Hub to share the image, and GitHub for the repository, issues and pull requests.
