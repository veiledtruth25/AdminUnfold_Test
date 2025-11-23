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
        
        return self.get_user_roles().first()
    
    def get_active_role_name(self, request=None):
        """Mendapatkan nama role aktif"""
        active_role = self.get_active_role(request)
        if active_role:
            return active_role.role_name
        return "No Active Role"
