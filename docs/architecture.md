# Clinic Management System Architecture

```text
Browser
  -> Flask templates and REST API
  -> Service and route modules
  -> SQLAlchemy ORM
  -> PostgreSQL
```

Production support services:

- Nginx reverse proxy
- Gunicorn WSGI server
- PostgreSQL managed database
- Private file storage for attachments
- Encrypted backups
- Centralized logs and audit review

## ER Diagram

```text
users 1---* visits
users 1---* audit_logs
patients 1---* visits
patients 1---* medical_histories
patients 1---* prescriptions
patients 1---* attachments
visits 1---* prescriptions
visits 1---* attachments
prescriptions 1---* prescription_items
```
