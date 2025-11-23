**RUN COMMAND START**
cd app
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install django psycopg2-binary django-unfold
django-admin startproject core .
python manage.py startapp users
python manage.py startapp roles
cd ..
# run docker with new build "docker compose up -d --build"
# stop docker with clear volume "docker compose down -v"

**RUN COMMAND END**
### 📁 Create Files
1. **users/managers.py**
```
from django.contrib.auth.base_user import BaseUserManager

class UserManager(BaseUserManager):
    def create_user(self, username, email_addr, password=None, **extra_fields):
        if not username:
            raise ValueError("Username wajib diisi")
        if not email_addr:
            raise ValueError("Email wajib diisi")

        email_addr = self.normalize_email(email_addr)

        user = self.model(
            username=username, 
            email_addr=email_addr, 
            **extra_fields
        )
        user.set_password(password)  # Ini akan otomatis hash password
        user.save(using=self._db)

        return user

    def create_superuser(self, username, email_addr, password=None, **extra_fields):
        # extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)

        # if extra_fields.get("is_staff") is not True:
        #     raise ValueError("Superuser harus memiliki is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser harus memiliki is_superuser=True.")

        return self.create_user(username, email_addr, password, **extra_fields)
```
### 📁 Modified Files
1. **core/settings.py**
- add "import os"
- change INSTALLED_APPS with this
```
INSTALLED_APPS = [
    "unfold",  # before django.contrib.admin
    "unfold.contrib.filters",  # optional, if special filters are needed
    "unfold.contrib.forms",  # optional, if special form elements are needed
    "unfold.contrib.inlines",  # optional, if special inlines are needed
    "unfold.contrib.import_export",  # optional, if django-import-export package is used
    "unfold.contrib.guardian",  # optional, if django-guardian package is used
    "unfold.contrib.simple_history",  # optional, if django-simple-history package is used
    "unfold.contrib.location_field",  # optional, if django-location-field package is used
    "unfold.contrib.constance",  # optional, if django-constance package is used

    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    
    'users',
    'roles',
]
```
- add "AUTH_USER_MODEL = 'users.User'"
- change DATABASES with this
```
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.environ.get("DB_NAME"),
        'USER': os.environ.get("DB_USER"),
        'PASSWORD': os.environ.get("DB_PASSWORD"),
        'HOST': os.environ.get("DB_HOST"),
        'PORT': os.environ.get("DB_PORT"),
    }
}
```
2. **users/models.py**
-- change all with this
```
from django.db import models
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.utils import timezone
from .managers import UserManager

class User(AbstractBaseUser, PermissionsMixin):
    user_id = models.BigAutoField(primary_key=True)

    username = models.CharField(max_length=150, unique=True)
    first_name = models.CharField(max_length=150, blank=True, null=True)
    last_name = models.CharField(max_length=150, blank=True, null=True)

    email_addr = models.EmailField(unique=True)
    user_addr = models.TextField(blank=True, null=True)

    password = models.CharField('password', max_length=255, db_column='pass_hash')

    is_active = models.BooleanField(default=True)
    is_superuser = models.BooleanField(default=False)

    last_login = models.DateTimeField(blank=True, null=True)

    created_at = models.DateTimeField(default=timezone.now)
    created_by = models.CharField(max_length=150, blank=True, null=True)
    updated_at = models.DateTimeField(blank=True, null=True)
    updated_by = models.CharField(max_length=150, blank=True, null=True)

    USERNAME_FIELD = "username"
    REQUIRED_FIELDS = ["email_addr"]

    objects = UserManager()

    class Meta:
        db_table = "mst_user"
        verbose_name = "User"
        verbose_name_plural = "Users"

    def __str__(self):
        return self.username
    
    @property
    def is_staff(self):
        return True
    
    def get_user_roles(self):
        """Mendapatkan semua role user"""
        return self.roles.filter(is_active=True)
    
    def get_active_role(self, request=None):
        """Mendapatkan active role dari session"""
        if request and 'active_role_id' in request.session:
            try:
                from roles.models import Role
                return Role.objects.get(
                    role_id=request.session['active_role_id'],
                    is_active=True,
                    users=self
                )
            except Role.DoesNotExist:
                pass
        
        # Default: return first role
        return self.get_user_roles().first()
    
    def get_active_role_name(self, request=None):
        """Mendapatkan nama role aktif"""
        active_role = self.get_active_role(request)
        if active_role:
            return active_role.role_name
        return "No Active Role"
```
