"""
Custom User Model dengan Role-Based Permission System
"""
from django.db import models
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.utils import timezone
from .managers import UserManager


class User(AbstractBaseUser, PermissionsMixin):
    """
    Model User custom yang menggunakan sistem role-based permissions.
    Berbeda dengan Django default yang menggunakan username sebagai identitas,
    model ini support multiple roles per user.
    """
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
        """
        Property untuk kompatibilitas dengan Django admin.
        Semua user aktif dianggap sebagai staff untuk bisa akses admin panel.
        """
        return True
    
    def get_user_roles(self):
        """Mengambil semua role aktif yang dimiliki user"""
        return self.roles.filter(is_active=True)
    
    def get_active_role(self, request=None):
        """
        Mengambil role yang sedang aktif dari session.
        Jika tidak ada di session, return role pertama user.
        
        Args:
            request: HttpRequest object (optional)
        
        Returns:
            Role: Role object atau None
        """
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
        """
        Mengambil nama role yang sedang aktif.
        Berguna untuk ditampilkan di UI.
        """
        active_role = self.get_active_role(request)
        if active_role:
            return active_role.role_name
        return "Tidak Ada Role Aktif"
    
    def has_perm(self, perm, obj=None):
        """
        Override method has_perm untuk menggunakan RolePermission system.
        Method ini dipanggil Django untuk cek permission.
        
        Args:
            perm: String permission dalam format 'app_label.action_model'
                  Contoh: 'users.add_user', 'roles.change_role'
            obj: Object yang akan dicek (optional, untuk row-level permissions)
        
        Returns:
            bool: True jika user punya permission, False jika tidak
        """
        # Superuser selalu punya semua permissions
        if self.is_superuser:
            return True
        
        # User tidak aktif tidak punya permission apapun
        if not self.is_active:
            return False
        
        # Parse permission string
        if '.' not in perm:
            return False
        
        try:
            app_label, codename = perm.split('.')
            action, model = codename.split('_', 1)
            
            # Cek semua role yang dimiliki user
            user_roles = self.get_user_roles()
            
            for role in user_roles:
                from django.contrib.contenttypes.models import ContentType
                try:
                    content_type = ContentType.objects.get(
                        app_label=app_label,
                        model=model
                    )
                    
                    # Cek RolePermission
                    role_perms = role.role_permissions.filter(
                        content_type=content_type,
                        is_active=True
                    )
                    
                    for role_perm in role_perms:
                        # Map action ke field permission yang sesuai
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
        """
        Override method has_module_perms untuk menggunakan RolePermission system.
        Menentukan apakah user bisa akses app/module tertentu.
        
        Args:
            app_label: Label aplikasi yang akan dicek (contoh: 'users', 'roles')
        
        Returns:
            bool: True jika user punya minimal 1 permission di app ini
        """
        # Superuser selalu punya semua permissions
        if self.is_superuser:
            return True
        
        # User tidak aktif tidak punya permission apapun
        if not self.is_active:
            return False
        
        # Cek apakah user punya permission di app ini
        user_roles = self.get_user_roles()
        
        for role in user_roles:
            from django.contrib.contenttypes.models import ContentType
            content_types = ContentType.objects.filter(app_label=app_label)
            
            # Jika role punya permission untuk model di app ini, return True
            if role.role_permissions.filter(
                content_type__in=content_types,
                is_active=True
            ).exists():
                return True
        
        return False
