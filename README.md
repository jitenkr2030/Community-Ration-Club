# Community Ration Club — Full-stack starter

A runnable development foundation containing a Django REST API and an Expo React Native customer app.

## Included
- Django + Django REST Framework + SimpleJWT
- SQLite by default for quick local development; PostgreSQL configuration through environment variables
- Users, annual memberships, communities, catalogue, cart, orders, monthly procurement cycles, supplier quotations and demand aggregation foundations
- Django admin
- Expo customer app with login/register, membership status, catalogue, cart, orders and profile
- Demo seed command

> This is a functional MVP foundation, not a fully audited production deployment. Payment and OTP providers are intentionally adapter-ready/demo-only. Do not collect real payments or deploy publicly until payment webhooks, OTP delivery, privacy, tax, FSSAI/Legal Metrology applicability, security, monitoring and operational policies are configured and tested.

## Requirements
- Python 3.11+ (3.12 recommended)
- Node.js 20+
- npm
- Expo Go or Android Studio emulator

## 1. Start backend

```bash
cd backend
python -m venv .venv
# Linux/macOS
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env
python manage.py makemigrations core
python manage.py migrate
python manage.py seed_demo
python manage.py createsuperuser
python manage.py runserver 0.0.0.0:8000
```

API root: http://127.0.0.1:8000/api/v1/  
Admin: http://127.0.0.1:8000/admin/  
Health: http://127.0.0.1:8000/api/v1/health/

Demo account created by `seed_demo`:
- username: `demo`
- password: `Demo@12345`

Change/remove demo credentials before any shared environment.

### PostgreSQL
Set `DB_ENGINE=postgres` and configure `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT` in `.env`, then run migrations. Install PostgreSQL and create the database/user first.

## 2. Start Expo app

```bash
cd mobile
npm install
cp .env.example .env
npx expo start
```

Set `EXPO_PUBLIC_API_URL` in `mobile/.env`:
- Android emulator: `http://10.0.2.2:8000/api/v1`
- Physical Android phone: `http://YOUR_COMPUTER_LAN_IP:8000/api/v1`
- iOS simulator: `http://127.0.0.1:8000/api/v1`

Phone and computer must be on the same network. Allow port 8000 through your firewall. The Django server is already instructed to listen on `0.0.0.0` in the run command.

## 3. Main API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/auth/register/` | Create account |
| POST | `/auth/token/` | Obtain JWT |
| POST | `/auth/token/refresh/` | Refresh JWT |
| GET | `/auth/me/` | Current profile |
| GET | `/memberships/plans/` | Membership plans |
| GET | `/memberships/current/` | Current membership |
| POST | `/memberships/activate-demo/` | Development-only simulated activation |
| GET | `/communities/` | Active communities |
| GET | `/products/` | Product catalogue |
| GET | `/products/categories/` | Categories |
| GET/POST | `/cart/` | Read/create cart |
| POST | `/cart/items/` | Add cart item |
| PATCH/DELETE | `/cart/items/{id}/` | Update/remove cart item |
| GET/POST | `/orders/` | List/create orders |
| GET | `/orders/{id}/` | Order detail |
| GET | `/procurement/cycles/` | Open procurement cycles |
| GET | `/savings/summary/` | Savings summary |
| GET | `/health/` | Health check |

All endpoints except registration, token, plans, communities, products and health require JWT authentication unless noted. Product catalogue and cart endpoints enforce active membership.

## 4. Important implementation notes
- Demo activation is deliberately labelled and must be disabled/replaced before production.
- Real recurring membership mandates need explicit opt-in, provider-hosted mandate registration, signed webhook verification, idempotency and compliant notifications.
- Order creation stores price snapshots. Inventory reservation and supplier purchase-order execution need further operational hardening before live fulfilment.
- Use HTTPS, secure secret management, PostgreSQL, Redis/Celery, object storage, backups, logging and monitoring in production. Run `python manage.py makemigrations core` whenever models change and commit generated migration files.
- Add tests and CI before release. Run `python manage.py check --deploy` after production settings are completed.

## Project structure
```
community-ration-club/
  backend/   Django REST API
  mobile/    Expo React Native app
```
