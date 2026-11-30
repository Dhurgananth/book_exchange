
#!/usr/bin/env bash
set -o errexit

pip install -r requirements.txt

python manage.py collectstatic --noinput

python manage.py migrate

python manage.py shell <<'PY'
import os
from django.contrib.auth import get_user_model

User = get_user_model()

username = os.environ.get("DJANGO_SUPERUSER_USERNAME")
email = os.environ.get("DJANGO_SUPERUSER_EMAIL")
password = os.environ.get("DJANGO_SUPERUSER_PASSWORD")

if not username or not email or not password:
    raise Exception("Admin environment variables are missing!")

user, created = User.objects.get_or_create(
    username=username,
    defaults={"email": email}
)

user.email = email
user.is_staff = True
user.is_superuser = True
user.set_password(password)
user.save()

print("Admin user created successfully!" if created else "Admin user updated successfully!")
PY
