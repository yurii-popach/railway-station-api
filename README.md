# Railway Station API

REST API на Django REST Framework для керування залізничною станцією, маршрутами, рейсами та бронюванням квитків.

## Можливості

- JWT-автентифікація за email (`/api/user/token/`, `/api/user/token/refresh/`)
- Керування станціями, маршрутами, типами поїздів, поїздами, бригадами та рейсами
- Перегляд довідників, створення замовлень і бронювання місць для автентифікованих користувачів
- Фільтрація рейсів за станцією відправлення, призначення та датою
- Перегляд зайнятих місць на рейсі (`GET /api/journeys/<id>/taken-seats/`)
- Перевірка унікальності квитка (захист від дублювання `journey`, `cargo`, `seat` з `400 Bad Request`)
- Валідація перетину розкладів (поїзд не може бути призначений на рейси, що накладаються)
- Панель адміністратора Django

## Технологічний стек

- Python 3.13+
- Django 6.1
- Django REST Framework 3.18
- SimpleJWT (JWT-автентифікація)
- SQLite
- flake8 для перевірки стилю коду

## Початок роботи

### Передумови

Python 3.13 або новіша версія та Git.

### Крок 1. Клонування репозиторію

```powershell
git clone [https://github.com/yurii-popach/railway-station-api.git](https://github.com/yurii-popach/railway-station-api.git)
cd railway-station-api