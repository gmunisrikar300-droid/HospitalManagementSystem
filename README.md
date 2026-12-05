# Hospital Management System (HMS)

React + Django REST Framework + PostgreSQL + Redis/Celery, following the project guide.

## What is implemented now

| Area | Status |
|---|---|
| Individual employee accounts, JWT login, refresh-token rotation + blacklist, logout, login rate limit (10/min) | Done |
| Role checks on every API (ADMIN, RECEPTIONIST, DOCTOR) | Done |
| Employee management (auto IDs REC0001, DOC0001…, deactivate instead of delete) | Done |
| Dynamic departments, specialties, branches (admin screens + API) | Done |
| Patients: registration, generated PAT IDs, search, duplicate detection | Done |
| Appointments: booking in a transaction, doctor row lock, conflict + clinic-hours checks, reschedule, cancel, check-in queue | Done |
| Doctor sees only their own appointments and allocated patients (server-enforced) | Done |
| Append-only audit log (logins, bookings, patient views, employee changes) | Done |
| React: login, protected routes, admin / reception / doctor dashboards | Done |
| Docker Compose (Postgres, Redis, Celery, backend, frontend) | Done |

## Not built yet (next modules)
Clinical notes/prescriptions, pharmacy, laboratory, billing/insurance, admissions/beds, nursing,
patient portal, notifications, analytics, MFA, password reset, AI Medicine Helper, Telugu UI.
Per the guide: complete and test module by module. Do not use real patient data until security, privacy
and legal review is complete.

## Run locally (Windows PowerShell)
```powershell
cd backend
py -m venv venv
.\venv\Scripts\Activate.ps1      # if blocked: Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
pip install -r requirements.txt
python manage.py makemigrations accounts hospital patients appointments audit
python manage.py migrate
python manage.py seed_demo        # synthetic users + departments (DEBUG only)
python manage.py runserver
```
Second terminal:
```powershell
cd frontend
npm install
npm run dev                       # http://localhost:5173
```
Demo logins (password printed by `seed_demo`): `admin1`, `reception1`, `reception2`, `surgeon1`, `surgeon2`, `cardio1`, `cardio2`.

Run the tests: `python manage.py test`

## Docker
`copy .env.example .env`, edit values, then `docker compose up --build`
and run `docker compose exec backend python manage.py makemigrations accounts hospital patients appointments audit`
(first time only), then `docker compose exec backend python manage.py seed_demo`.

## API summary
`POST /api/auth/login|refresh|logout/`, `GET /api/auth/me/`
`/api/employees/` (+ `{id}/deactivate|activate/`) · `/api/departments/` (+ `{id}/doctors/`) · `/api/specialties/` · `/api/branches/`
`/api/patients/?q=` · `/api/appointments/?date=&status=` (+ `reschedule`, `cancel`, `check-in`, `start`, `complete`) · `/api/audit-logs/`

## Security notes
- Permissions live in Django (`accounts/permissions.py`); React guards are only for navigation.
- `booked_by` and `status` are never accepted from clients; the doctor is validated against the department.
- Refresh token is kept in `sessionStorage`; for production prefer an HttpOnly cookie flow.
- Before production: HTTPS, MFA for privileged accounts, private document storage, encrypted backups,
  restore tests, security/load testing and review of Indian healthcare/data-protection requirements.
