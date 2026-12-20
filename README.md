# Railway Station API

RESTful API service for managing railway stations, routes, trains, crews, journeys, orders, and tickets, built with Django and Django REST Framework.

## Features

- **JWT Authentication & User Management**: User registration, profile management, and JWT token authentication (`SimpleJWT`).
- **Role-Based Permissions**:
  - **Admin users**: Full CRUD access to stations, routes, train types, trains, crews, and journeys.
  - **Authenticated users**: Can view stations, routes, trains, and journeys, check available/taken seats, and create/view their own orders and tickets.
  - **Unauthenticated users**: Read-only access to public schedule endpoints (or token/registration endpoints).
- **Filtering & Search**:
  - Filter journeys by departure date, source station, and destination station.
  - Filter routes by source and destination.
- **Custom Seat Tracking**: Dedicated endpoint/logic to inspect taken and available seats per carriage for a specific journey.
- **API Documentation**: Interactive OpenAPI / Swagger UI and ReDoc documentation (`drf-spectacular`).
- **Dockerized Setup**: Ready-to-run configuration with PostgreSQL and Django via Docker Compose.

## Tech Stack

- Python 3.13
- Django & Django REST Framework
- PostgreSQL 17 / SQLite
- SimpleJWT (`djangorestframework-simplejwt`)
- `drf-spectacular` (Swagger / OpenAPI)
- Docker & Docker Compose

## Local Setup (without Docker)

1. Clone the repository and switch to `develop`:
   ```bash
   git clone [https://github.com/yurii-popach/railway-station-api.git](https://github.com/yurii-popach/railway-station-api.git)
   cd railway-station-api
   git checkout develop