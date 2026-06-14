# Clinic Management System

A secure Flask + PostgreSQL clinic management application for patient registration, visits, medical histories, prescriptions, lab attachments, printable reports, REST APIs, audit logging, and role-based access control.

## Features

- Patient registration and search by name, mobile, and patient ID
- Patient profile with visits, medical history, prescriptions, and lab reports
- Visit tracking with diagnosis, notes, follow-up date, and consultation fee
- Prescription builder with printable prescription view
- Printable patient report
- Lab report upload and protected download
- Admin, doctor, and receptionist roles
- Audit logs for login, view, create, upload, print, report, and download actions
- REST API under `/api/v1`
- PostgreSQL-ready configuration with SQLite fallback for local demo use

## Quick Start

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
flask --app run.py init-db
flask --app run.py seed-demo
flask --app run.py run --debug
```

Demo login:

```text
admin@clinic.local / Admin@12345
```

The app defaults to `clinic_dev.db` for local development. For PostgreSQL, create `.env` from `.env.example` and set `DATABASE_URL`.

## Roles

- `admin`: manage users, patients, visits, prescriptions, reports, attachments, and audit logs
- `doctor`: view patients, add histories, add visits, create prescriptions, view reports, download lab reports
- `receptionist`: register/search patients, create visits, upload lab reports, print prescriptions

## REST API

Authenticated routes use the same Flask session login as the web UI.

```text
GET    /api/v1/health
POST   /api/v1/patients
GET    /api/v1/patients
GET    /api/v1/patients/<id>
PUT    /api/v1/patients/<id>
DELETE /api/v1/patients/<id>
POST   /api/v1/patients/<id>/medical-history
GET    /api/v1/patients/<id>/medical-history
POST   /api/v1/patients/<id>/visits
GET    /api/v1/patients/<id>/visits
GET    /api/v1/visits/<id>
PUT    /api/v1/visits/<id>
POST   /api/v1/visits/<id>/prescriptions
GET    /api/v1/patients/<id>/prescriptions
GET    /api/v1/prescriptions/<id>
GET    /api/v1/patients/<id>/full-history
```

## Production Deployment

Recommended stack:

- Nginx reverse proxy
- Gunicorn WSGI server
- PostgreSQL managed database
- Private file storage mounted at `UPLOAD_FOLDER`
- TLS, secure cookies, encrypted backups, monitoring, and centralized logs

Docker Compose is included for a PostgreSQL-backed local production-like environment:

```bash
docker compose up --build
```

## Security Notes

- Passwords are hashed using Werkzeug's password hashing.
- CSRF protection is enabled for browser forms.
- API routes are login-protected and role-protected.
- File uploads are extension-restricted, stored outside static assets, and downloaded only through protected routes.
- Audit logs capture sensitive operations.
- Do not log patient clinical data in production application logs.
- Use HTTPS and set `SESSION_COOKIE_SECURE=true` in production.

## Documentation

- Architecture and ER diagram: `docs/architecture.md`
- PostgreSQL schema: `docs/schema.sql`
