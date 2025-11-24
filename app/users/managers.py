"""
Custom UserManager untuk User model
"""
from django.contrib.auth.base_user import BaseUserManager


class UserManager(BaseUserManager):
    """
    Manager untuk User model yang menghandle pembuatan user biasa dan superuser.
    """
    
    def create_user(self, username, email_addr, password=None, **extra_fields):
        """
        Membuat dan menyimpan user biasa.
        
        Args:
            username: Username user (required)
            email_addr: Email address user (required)
            password: Password user (optional)
            **extra_fields: Field tambahan untuk user
        
        Returns:
            User: User object yang telah dibuat
        """
        if not username:
            raise ValueError("Username wajib diisi")
        if not email_addr:
            raise ValueError("Email wajib diisi")

        # Normalize email (lowercase domain part)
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
        """
        Membuat dan menyimpan superuser.
        Superuser memiliki semua permissions tanpa perlu role.
        
        Args:
            username: Username superuser (required)
            email_addr: Email address superuser (required)
            password: Password superuser (optional)
            **extra_fields: Field tambahan untuk superuser
        
        Returns:
            User: Superuser object yang telah dibuat
        """
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)

        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser harus memiliki is_superuser=True.")

        return self.create_user(username, email_addr, password, **extra_fields)
