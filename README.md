## Run with Docker

Docker Desktop must be installed.

```powershell
Copy-Item .env.sample .env
docker compose up --build
```

Open a second terminal and run:

```powershell
docker compose exec web python manage.py loaddata data.json
docker compose exec web python manage.py createsuperuser
```

- API root: http://127.0.0.1:8000/api/
- Swagger documentation: http://127.0.0.1:8000/api/doc/swagger/
- Admin panel: http://127.0.0.1:8000/admin/

Stop the containers with `docker compose down`
(add `-v` to also remove the database volume).

## Getting access

- Create a user: `POST /api/user/register/`
- Get a JWT token: `POST /api/user/token/`
- Send the token in the header `Authorization: Bearer <access token>`
- Demo data (stations, routes, trains, journeys) is loaded with `loaddata data.json`.
  Users are not included, so register your own user or run `createsuperuser`.