# Community Library & Book Exchange Hub

Django 5.2 project for Practical Question 2. Uses SQLite locally.

## Run locally

```bash
python -m venv venv
# Windows: venv\Scripts\activate
# macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
python manage.py makemigrations books
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000/.

## Render

Build command: `./build.sh`

Start command: `gunicorn book_exchange.wsgi:application`

Set `SECRET_KEY`, `DEBUG=False`, `ALLOWED_HOSTS=.onrender.com` and `CSRF_TRUSTED_ORIGINS=https://YOUR-SERVICE.onrender.com`.

Important: Render's free filesystem is ephemeral. SQLite data and uploaded avatars are not durable across restarts/redeployments. Use persistent storage or PostgreSQL plus persistent object/media storage for production. This project is configured for SQLite local practical use.
