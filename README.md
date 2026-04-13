# Voice Transcription Prototype

This prototype records audio in the browser, uploads it to a Django backend, stores the job in SQLite, and transcribes it offline with `faster-whisper`.

## Stack

- Django templates for the single HTML page
- Django REST Framework for the upload and status APIs
- SQLite for job storage
- `faster-whisper` with the `small.en` model
- A simple Django management command as the background worker

## Setup

```bash
./venv/bin/pip install -r requirements.txt
./venv/bin/python manage.py migrate
./venv/bin/python manage.py warm_whisper_model
```

`warm_whisper_model` downloads the configured model once so later transcriptions run fully offline.

## Run

Start the web server:

```bash
./venv/bin/python manage.py runserver
```

Start the worker in another terminal:

```bash
./venv/bin/python manage.py run_transcription_worker
```

Open `http://127.0.0.1:8000/`, record audio, upload it, and wait for the worker to finish.


TMUX
tmux list-sessions
tmux attach -t <session_name>
Ctrl+b then n, or p