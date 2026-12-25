# Railway Station API

REST API for a railway station built with Django and Django REST Framework.
Users browse routes and journeys and book tickets; admins manage the data.

## Features

- JWT authentication with email login and user registration
  (passwords are checked with Django password validators)
- Stations, routes, train types, trains, crews and journeys:
  full CRUD for admins, read-only for everyone else
- Orders with tickets: users see only their own orders, staff see all of them
- Pagination on all list endpoints (10 items per page, `?page=2`)
- Filtering (invalid values return `400 Bad Request`):
  - journeys by `source`, `destination`, `train` and `train_type` (ids)
  - routes by `source` and `destination` (ids)
  - trains by `train_type` (id)
- Search and ordering filters
- Custom endpoint `GET /api/journeys/<id>/taken-seats/` returns occupied
  cargo and seat pairs of a journey
- Data integrity:
  - a seat can be sold only once per journey, cargo and seat numbers must
    exist in the train
  - an order is created in one transaction: if a seat is taken in the
    meantime, the API returns `400` and nothing is saved
  - route stations must differ, journey arrival must be later than departure,
    a train cannot have overlapping journeys
  - stations, routes, train types, trains and journeys that are in use
    cannot be deleted (`409 Conflict`)
- Swagger documentation at `/api/doc/swagger/`
- PostgreSQL configured through environment variables, Docker Compose setup
- Demo data fixture `data.json`

## Tech stack

- Python 3.13
- Django, Django REST Framework
- SimpleJWT, drf-spectacular
- PostgreSQL 17 (SQLite is used when `POSTGRES_HOST` is not set)
- Docker and Docker Compose
- flake8

## Run locally (Windows PowerShell)

```powershell
git clone [https://github.com/yurii-popach/railway-station-api.git](https://github.com/yurii-popach/railway-station-api.git)
cd railway-station-api
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py loaddata data.json
python manage.py createsuperuser
python manage.py runserver
```

On Linux or macOS activate the environment with `source .venv/bin/activate`.
Without `POSTGRES_HOST` the project uses a local SQLite database.

## Run with Docker

Docker Desktop must be installed.

```powershell
git clone [https://github.com/yurii-popach/railway-station-api.git](https://github.com/yurii-popach/railway-station-api.git)
cd railway-station-api
Copy-Item .env.sample .env
```

Edit `.env` first and set your own `SECRET_KEY` (at least 32 characters)
and `POSTGRES_PASSWORD`. Then start the stack:

```powershell
docker compose up --build
```

The `web` container applies migrations on start. Wait for the line `Starting development server at http://0.0.0.0:8000/`
and run the next commands in a second terminal:

```powershell
docker compose exec web python manage.py loaddata data.json
docker compose exec web python manage.py createsuperuser
```

- API root: http://127.0.0.1:8000/api/
- Swagger documentation: http://127.0.0.1:8000/api/doc/swagger/
- Admin panel: http://127.0.0.1:8000/admin/

Stop the containers with `docker compose down`
(add `-v` to also remove the database volume).

## Environment variables

| Variable | Description | Default |
|---|---|---|
| `SECRET_KEY` | Django secret key | insecure development key |
| `DEBUG` | `True` or `False` | `True` |
| `ALLOWED_HOSTS` | comma separated hosts | `127.0.0.1,localhost` |
| `POSTGRES_HOST` | enables PostgreSQL when set | not set (SQLite) |
| `POSTGRES_PORT` | database port | `5432` |
| `POSTGRES_DB` | database name | required with PostgreSQL |
| `POSTGRES_USER` | database user | required with PostgreSQL |
| `POSTGRES_PASSWORD` | database password | required with PostgreSQL |

## Getting access

- Create a user: `POST /api/user/register/`
- Get a JWT token: `POST /api/user/token/`
- Refresh a token: `POST /api/user/token/refresh/`
- Send the token in the header `Authorization: Bearer <access token>`
- `data.json` contains stations, routes, trains, crews and journeys.
  It has no users, so register one or run `createsuperuser`.

## Tests and code style

```powershell
python manage.py test
flake8
```