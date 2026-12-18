# Railway Station API

API service for managing a railway station and booking train tickets, written with Django REST Framework.

## Features

- JWT authentication with email login
- Admin manages stations, routes, train types, trains, crews and journeys
- Authenticated users browse data and book tickets
- Journey filtering by source, destination and date
- Available seats shown for each journey
- Custom logic: a train cannot be assigned to overlapping journeys

## Installing using GitHub (Windows PowerShell)

```powershell
git clone https://github.com/yurii-popach/railway-station-api.git
cd railway-station-api
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

On Linux or macOS activate with `source venv/bin/activate`.

## Getting access

- Register a user: `/api/user/register/`
- Get an access token: `/api/user/token/`
- Send it in the header: `Authorization: Bearer <access token>`
- To use the Browsable API, log in at `/api-auth/login/`
- API root: `/api/station/`