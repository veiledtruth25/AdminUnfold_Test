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
        user.set_password(password)
        user.save(using=self._db)

        return user

    def create_superuser(self, username, email_addr, password=None, **extra_fields):
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)

        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser harus memiliki is_superuser=True.")

        return self.create_user(username, email_addr, password, **extra_fields)