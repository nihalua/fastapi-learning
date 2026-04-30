# Personal Job Application Tracker API

A REST API built during the Motopp IT Bootcamp to track my own job applications
in the Dutch tech market. It puts FastAPI fundamentals — routing, dependency
injection, Pydantic validation, and SQLAlchemy ORM — to practical use rather
than the usual toy "hello world" examples.

## Tech stack

- FastAPI — web framework and OpenAPI generation
- SQLAlchemy 2.x — ORM (synchronous Session)
- SQLite — single-file database (`applications.db`)
- Pydantic v2 — request/response validation and serialisation
- Uvicorn — ASGI server

## Features

- `POST   /applications/`        — create a new job application (201)
- `GET    /applications/`        — list all applications; filter by `?status=`
- `GET    /applications/stats`   — count of applications per status
- `GET    /applications/{id}`    — fetch one application (404 if missing)
- `PUT    /applications/{id}`    — partial update (404 if missing)
- `DELETE /applications/{id}`    — remove an application (204, 404 if missing)

## Data model

| Field        | Type     | Notes                                                  |
|--------------|----------|--------------------------------------------------------|
| id           | int      | Primary key, auto-increment                            |
| company      | str      | Max 200 chars, required                                |
| position     | str      | Max 200 chars, required                                |
| applied_date | date     | ISO-8601 date, required                                |
| status       | str enum | applied / interview / rejected / offer / accepted      |
| source       | str      | Optional, max 100 chars (e.g. "LinkedIn", "referral") |
| notes        | str      | Optional, free text                                    |
| created_at   | datetime | Set automatically on create                            |
| updated_at   | datetime | Updated automatically on every PUT                     |

## Run locally

```bash
pip install fastapi sqlalchemy pydantic uvicorn
uvicorn main:app --reload
```

Interactive docs: http://127.0.0.1:8000/docs

## Project structure

```
main.py       — FastAPI app, all route handlers, startup table creation
database.py   — SQLAlchemy engine, SessionLocal, Base, get_db dependency
models.py     — JobApplication ORM model
schemas.py    — Pydantic schemas: Create, Update, Read, StatsResponse
```

## Why this project

This API grew from a real need: keeping track of dozens of applications
across LinkedIn, direct company sites, and referrals while job-hunting in
the Dutch tech market is genuinely hard to do in a spreadsheet. Building
a small but complete CRUD API to manage it was the natural next step after
learning FastAPI basics. The project demonstrates endpoint design, status
filtering, and basic aggregation — practical patterns that appear in almost
every backend service.
