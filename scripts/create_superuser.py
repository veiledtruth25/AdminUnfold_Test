import os
from django.contrib.auth import get_user_model

User = get_user_model()

USERNAME = os.environ.get("DJANGO_SUPERUSER_USERNAME", "admin")
EMAIL = os.environ.get("DJANGO_SUPERUSER_EMAIL", "admin@example.com")
PASSWORD = os.environ.get("DJANGO_SUPERUSER_PASSWORD", "admin123")

# Hanya create jika belum ada user
if not User.objects.filter(username=USERNAME).exists():
    User.objects.create_superuser(
        username=USERNAME,
        email_addr=EMAIL,
        password=PASSWORD
    )
    print("Superuser berhasil dibuat!")
else:
    print("Superuser sudah ada — skip.")
