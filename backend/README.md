# Post App Backend

A Twitter-like demo application built with **FastAPI** and **Python 3.13+**.

## Setup

### 1. Create and activate the virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

If the `.venv` already exists, just activate it:

```bash
source .venv/bin/activate
```

### 2. Configure environment variables

```bash
cp .env.sample .env
```

Edit `.env` and set a value for `JWT_SECRET_KEY` (required). The `DB_TYPE` defaults to `memory`, which needs no external services.

### 3. Run the app

```bash
uvicorn main:app --reload --app-dir src
```

The server starts at `http://127.0.0.1:8000`. Interactive API docs are available at `http://127.0.0.1:8000/docs`.

## Database options

Set `DB_TYPE` in your `.env` to choose a storage backend:

| Value      | Description                        | Requires            |
|------------|------------------------------------|----------------------|
| `memory`   | In-memory storage (default)        | Nothing              |
| `mysql`    | MySQL 8.0                          | Docker               |
| `dynamodb` | DynamoDB via LocalStack            | Docker               |

### MySQL

```bash
docker compose up mysql -d
```

### DynamoDB (LocalStack)

```bash
docker compose up localstack -d
```

## Running tests

```bash
pytest
```
