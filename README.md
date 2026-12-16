# Quiz Game 



## What this is

A multiple-choice quiz built with Python and FastAPI. Players answer a series of shuffled questions in the browser, get instant feedback after each answer, and see their final score next to the all-time highscore, which is saved to disk.

## How to run it

### With Docker

    docker run -d --name things -p 8080:8000 pierrmon/team-07:stage-2

Then open http://localhost:8080. Or build it yourself: `docker build -t things:dev .`

More about the container: [docs/container.md](docs/container.md)

### Without Docker

You need Python 3.10 or newer.

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Then open http://127.0.0.1:8000 in your browser. Stop it with `Ctrl+C`.

The `json` module reads and writes the highscore in `data.json`. Because the file is on disk, the highscore survives a restart, while games in progress (kept in memory) are lost.

## Team

<!-- One row per person: GitHub username and what you mainly take care of.
No real names: this repository is public. -->

| GitHub | Mainly takes care of |
|---|---|
| TownMax | `main.py`: web routes and game state |
| Pierrmon | `quiz.py`: questions, shuffling and answer checking |
| Ventspils | `storage.py`: highscore persistence in 'data.json' |


## How we work

<!-- How your team uses Git. For example:
- one branch per issue, named after it: `12-add-glossary`
- every pull request needs one approval from another team member
- the author merges after the approval
- every pull request adds a line to CHANGELOG.md
-->
How the team worked:


- created and assigned issues to each member before starting the project
- one branch per issue, named after it
- while working on an issue, the issue was moved from "Todo" to "In Progress" by the member working on it
- when an issue was solved, it was then closed and moved to the "Done" column on the board.
- after solving an issue, the respective branch was deleted 
- Main branch was protected, nobody could push to it directly.
- every pull request needs one approval from another team member
- the author merges after the approval



## Sources

- 2026-11-10: Python documentation, used for understanding how routing between web pages works
- 2026-11-10: Google search on how FastAPI handles forms, used for understanding how the buttons send data to the routes

## Use of AI
- 2026-11-10: Claude, used for explaining and planning the routes in main.py, checked by testing every route in /docs
- 2026-11-13: Claude, used for suggesting changes to quiz.py so main.py can use it, checked by running the terminal game and the web routes
- 2026-11-15: Claude, used for the HTML templates and CSS, checked by playing full games in the browser (desktop and mobile view)


<!-- One entry per source, added on the day you use it:
- 2026-11-05: <title or link>, used for <what>
-->
- 2026-11-13: https://stackoverflow.com/questions/76406799/making-a-json-saving-system-for-my-python-game, used as a referance for storage.py

## Use of AI

<!-- One entry per use, added on the day you use it:
- 2026-11-05: <tool>, used for <what>, checked by <how you checked the result>
"none" is a valid entry.
-->
- 2026-11-13: Gemini, used for modifications of the storage.py code, the result was reviewed by Ventspils and later tested succesfully
- 2026-11-13: Claude, used for modification of the quiz.py code, checked by Pierrmon by review and testing in the terminal
- 2026-11-13: Claude, used for constricting the skeleton structure of the routing, reiewed by TownMax
- 2026-12-08: Claude, used for explaining the reasons behind the Dockerfile steps, checked by comparing it with the Dockerfile and running the image