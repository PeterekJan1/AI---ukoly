# TODO API

A REST API for managing a personal task list.

## Stack
- Python
- FastAPI
- SQLite (via built-in sqlite3 module)

## Features

- Create a new task
- List all tasks (with optional filter: done=true/false)
- Mark a task as done
- Delete a task

## API Endpoints

| Method | Path              | Description          |
|--------|-------------------|----------------------|
| GET    | /tasks            | List all tasks       |
| POST   | /tasks            | Create a new task    |
| PUT    | /tasks/{id}       | Update task (done)   |
| DELETE | /tasks/{id}       | Delete a task        |

## Data Model

```
Task:
  id         integer  (auto-increment primary key)
  title      string   (required, max 200 chars)
  done       boolean  (default: false)
  created_at string   (ISO 8601 timestamp)
```

## Run

```bash
uvicorn main:app --reload
```
