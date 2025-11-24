"""
Custom Authentication Backend untuk Role-Based Permission System

Backend ini menggantikan sistem permission bawaan Django dengan
sistem role-based permissions yang lebih fleksibel.
"""
from django.contrib.auth.backends import ModelBackend
from django.contrib.contenttypes.models import ContentType


class RolePermissionBackend(ModelBackend):
    """
    Backend autentikasi yang menggunakan RolePermission untuk permission checking.
    User dengan multiple roles akan mendapatkan gabungan semua permissions dari roles mereka.
    """
    
    def authenticate(self, request, username=None, password=None, **kwargs):
        """
        Menggunakan autentikasi default Django.
        Method ini tidak diubah karena proses login tetap menggunakan username/password.
        """
        return super().authenticate(request, username=username, password=password, **kwargs)
    
    def has_perm(self, user_obj, perm, obj=None):
        """
        Cek apakah user memiliki permission menggunakan RolePermission system.
        
        Args:
            user_obj: User object yang akan dicek
            perm: String permission dalam format 'app_label.action_model'
                  Contoh: 'users.add_user', 'roles.change_role'
            obj: Object untuk row-level permission (optional)
        
        Returns:
            bool: True jika user punya permission, False jika tidak
        """
        # User tidak aktif tidak punya permission
        if not user_obj.is_active:
            return False
        
        # Superuser punya semua permissions
        if user_obj.is_superuser:
            return True
        
        # Parse permission string
        if '.' not in perm:
            return False
        
        try:
            app_label, codename = perm.split('.')
            action, model = codename.split('_', 1)
            
            # Ambil semua role aktif user
            user_roles = user_obj.roles.filter(is_active=True)
            
            # Cek apakah ada role yang punya permission ini
            for role in user_roles:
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
    
    def has_module_perms(self, user_obj, app_label):
        """
        Cek apakah user memiliki permission untuk mengakses suatu app/module.
        
        Args:
            user_obj: User object yang akan dicek
            app_label: Label aplikasi (contoh: 'users', 'roles')
        
        Returns:
            bool: True jika user punya minimal 1 permission di app ini
        """
        # User tidak aktif tidak punya permission
        if not user_obj.is_active:
            return False
        
        # Superuser punya semua permissions
        if user_obj.is_superuser:
            return True
        
        # Cek apakah user punya permission di app ini
        user_roles = user_obj.roles.filter(is_active=True)
        
        for role in user_roles:
            # Ambil semua ContentType untuk app ini
            content_types = ContentType.objects.filter(app_label=app_label)
            
            # Jika role punya permission untuk model di app ini, return True
            if role.role_permissions.filter(
                content_type__in=content_types,
                is_active=True
            ).exists():
                return True
        
        return False
    
    def get_user_permissions(self, user_obj, obj=None):
        """
        Mengambil semua permission strings yang dimiliki user.
        
        Args:
            user_obj: User object
            obj: Object untuk row-level permission (optional)
        
        Returns:
            set: Set berisi permission strings (contoh: {'users.add_user', 'roles.view_role'})
        """
        # User tidak aktif tidak punya permission
        if not user_obj.is_active:
            return set()
        
        # Superuser punya semua permissions
        if user_obj.is_superuser:
            from django.contrib.auth.models import Permission
            return set(f"{p.content_type.app_label}.{p.codename}" for p in Permission.objects.all())
        
        permissions = set()
        user_roles = user_obj.roles.filter(is_active=True)
        
        # Kumpulkan semua permissions dari semua role user
        for role in user_roles:
            role_perms = role.role_permissions.filter(is_active=True)
            
            for role_perm in role_perms:
                ct = role_perm.content_type
                model = ct.model
                
                # Generate permission strings berdasarkan CRUD permissions
                if role_perm.can_create:
                    permissions.add(f"{ct.app_label}.add_{model}")
                if role_perm.can_read:
                    permissions.add(f"{ct.app_label}.view_{model}")
                if role_perm.can_update:
                    permissions.add(f"{ct.app_label}.change_{model}")
                if role_perm.can_delete:
                    permissions.add(f"{ct.app_label}.delete_{model}")
        
        return permissions
    
    def get_group_permissions(self, user_obj, obj=None):
        """
        Sistem ini tidak menggunakan groups Django, return empty set.
        Semua permissions dihandle melalui roles.
        """
        return set()
    
    def get_all_permissions(self, user_obj, obj=None):
        """
        Mengambil semua permissions yang dimiliki user (user + group permissions).
        Karena tidak menggunakan groups, ini sama dengan get_user_permissions.
        
        Args:
            user_obj: User object
            obj: Object untuk row-level permission (optional)
        
        Returns:
            set: Set berisi semua permission strings
        """
        # User tidak aktif tidak punya permission
        if not user_obj.is_active:
            return set()
        
        # Superuser punya semua permissions
        if user_obj.is_superuser:
            from django.contrib.auth.models import Permission
            return set(f"{p.content_type.app_label}.{p.codename}" for p in Permission.objects.all())
        
        return self.get_user_permissions(user_obj, obj)
