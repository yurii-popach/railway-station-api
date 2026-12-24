# Railway Station API

REST API for a railway station built with Django and Django REST Framework.
Users browse routes and journeys and book tickets; admins manage the data.

## Features

- JWT authentication with email login and user registration
- Stations, routes, train types, trains, crews and journeys:
  full CRUD for admins, read-only for everyone else
- Orders with tickets: users see only their own orders, staff see all of them
- Pagination on list endpoints
- Filtering:
  - journeys by `source`, `destination`, `train` and `train_type` (ids, `400 Bad Request` on invalid values)
  - routes by `source` and `destination` (ids)
  - trains by `train_type` (id)
- Search and ordering filters
- Custom endpoint `GET /api/journeys/<id>/taken-seats/` returns occupied
  cargo and seat pairs of a journey
- Data integrity & transactional validation:
  - a seat can be sold only once per journey
  - cargo and seat numbers must exist in the train
  - route stations must differ
  - journey arrival must be later than departure
  - a train cannot have overlapping journeys
  - atomic order creation (no partial records on failed requests)
  - `409 Conflict` when deleting protected objects (stations, trains, train types)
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
git clone https://github.com/yurii-popach/railway-station-api.git
cd railway-station-api
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py loaddata data.json
python manage.py createsuperuser
python manage.py runserver