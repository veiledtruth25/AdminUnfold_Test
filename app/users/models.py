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
    
    def has_perm(self, perm, obj=None):
        """Override has_perm untuk menggunakan RolePermission"""
        # Superuser always has all permissions
        if self.is_superuser:
            return True
        
        # Jika tidak aktif, tidak punya permission
        if not self.is_active:
            return False
        
        # Parse permission string (format: app_label.action_model)
        # Example: users.add_user, roles.change_role
        if '.' not in perm:
            return False
        
        try:
            app_label, codename = perm.split('.')
            action, model = codename.split('_', 1)
            
            # Get user roles
            user_roles = self.get_user_roles()
            
            # Check if any role has this permission
            for role in user_roles:
                from django.contrib.contenttypes.models import ContentType
                try:
                    content_type = ContentType.objects.get(
                        app_label=app_label,
                        model=model
                    )
                    
                    # Check RolePermission
                    role_perms = role.role_permissions.filter(
                        content_type=content_type,
                        is_active=True
                    )
                    
                    for role_perm in role_perms:
                        if action == 'add' and role_perm.can_create:
                            return True
                        elif action == 'view' and role_perm.can_read:
                            return True
                        elif action == 'change' and role_perm.can_update:
                            return True
                        elif action == 'delete' and role_perm.can_delete:
                            return True
                except ContentType.DoesNotExist:
                    continue
            
            return False
        except (ValueError, AttributeError):
            return False
    
    def has_module_perms(self, app_label):
        """Override has_module_perms untuk menggunakan RolePermission"""
        # Superuser always has all permissions
        if self.is_superuser:
            return True
        
        # Jika tidak aktif, tidak punya permission
        if not self.is_active:
            return False
        
        # Check if user has any permission in this app
        user_roles = self.get_user_roles()
        
        for role in user_roles:
            # Check if role has any permission for this app
            from django.contrib.contenttypes.models import ContentType
            content_types = ContentType.objects.filter(app_label=app_label)
            
            if role.role_permissions.filter(
                content_type__in=content_types,
                is_active=True
            ).exists():
                return True
        
        return False
