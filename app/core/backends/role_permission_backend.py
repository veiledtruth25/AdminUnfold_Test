"""
Custom Authentication Backend untuk menggunakan RolePermission system
"""
from django.contrib.auth.backends import ModelBackend
from django.contrib.contenttypes.models import ContentType


class RolePermissionBackend(ModelBackend):
    """
    Custom backend yang menggunakan RolePermission untuk permission checking
    """
    
    def authenticate(self, request, username=None, password=None, **kwargs):
        """Use default authentication"""
        return super().authenticate(request, username=username, password=password, **kwargs)
    
    def has_perm(self, user_obj, perm, obj=None):
        """
        Check if user has permission using RolePermission system
        """
        if not user_obj.is_active:
            return False
        
        # Superuser has all permissions
        if user_obj.is_superuser:
            return True
        
        # Parse permission string
        if '.' not in perm:
            return False
        
        try:
            app_label, codename = perm.split('.')
            action, model = codename.split('_', 1)
            
            # Get user roles
            user_roles = user_obj.roles.filter(is_active=True)
            
            # Check if any role has this permission
            for role in user_roles:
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
    
    def has_module_perms(self, user_obj, app_label):
        """
        Check if user has any permission in the given app
        """
        if not user_obj.is_active:
            return False
        
        # Superuser has all permissions
        if user_obj.is_superuser:
            return True
        
        # Check if user has any permission in this app
        user_roles = user_obj.roles.filter(is_active=True)
        
        for role in user_roles:
            # Check if role has any permission for this app
            content_types = ContentType.objects.filter(app_label=app_label)
            
            if role.role_permissions.filter(
                content_type__in=content_types,
                is_active=True
            ).exists():
                return True
        
        return False
    
    def get_user_permissions(self, user_obj, obj=None):
        """
        Return a set of permission strings the user has
        """
        if not user_obj.is_active:
            return set()
        
        if user_obj.is_superuser:
            # Return all permissions for superuser
            from django.contrib.auth.models import Permission
            return set(f"{p.content_type.app_label}.{p.codename}" for p in Permission.objects.all())
        
        permissions = set()
        user_roles = user_obj.roles.filter(is_active=True)
        
        for role in user_roles:
            role_perms = role.role_permissions.filter(is_active=True)
            
            for role_perm in role_perms:
                ct = role_perm.content_type
                model = ct.model
                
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
        We don't use groups, return empty set
        """
        return set()
    
    def get_all_permissions(self, user_obj, obj=None):
        """
        Return all permissions for the user
        """
        if not user_obj.is_active:
            return set()
        
        if user_obj.is_superuser:
            from django.contrib.auth.models import Permission
            return set(f"{p.content_type.app_label}.{p.codename}" for p in Permission.objects.all())
        
        return self.get_user_permissions(user_obj, obj)
