# Running the quiz in a container

## Why the app runs in a container

Every team member has a different setup: a different operating system, Python
version and installed packages. Code that works on one laptop can fail on another.
A container image packs the app together with the right Python version and the
exact packages from requirements.txt. Anyone with Docker can start the quiz with
one command, without installing Python or creating a virtual environment, and it
behaves the same on every computer.

## Which base image, and why

We use python:3.12-slim. It is the official Python image, so it is maintained and
trusted. The version is pinned to 3.12 instead of latest, so the build does not
suddenly change when a new Python version comes out. The slim variant contains
only what Python needs. This keeps the image small, makes it faster to download,
and leaves fewer extra programs that could have security problems.

## What each step in the Dockerfile achieves

WORKDIR sets one fixed folder inside the image for our app, so all other paths
can stay short. We then copy only requirements.txt and install the packages
before copying any code. Docker caches each step, so the slow installation is
only repeated when the requirements change, not every time we edit the code.
The option --no-cache-dir stops pip from keeping downloaded files, which makes
the image smaller. After that we copy the app folder, which is the step that runs
again when we change the code. EXPOSE documents that the app listens on port 8000.
Finally, CMD starts the app with uvicorn. The option --host 0.0.0.0 makes it
accept connections from outside the container; without it, the browser on the
laptop could not reach the page.