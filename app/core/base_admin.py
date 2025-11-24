"""
Base ModelAdmin dengan Role-Based Permission Checking
"""
from django.contrib import admin
from django.contrib.contenttypes.models import ContentType


class RoleBasedModelAdmin(admin.ModelAdmin):
    """
    Base ModelAdmin yang menggunakan active role untuk permission checking
    """
    
    def _get_active_role(self, request):
        """Get active role from session or request"""
        if hasattr(request, 'active_role'):
            return request.active_role
        
        if request.user.is_authenticated and not request.user.is_superuser:
            active_role_id = request.session.get('active_role_id')
            if active_role_id:
                return request.user.roles.filter(role_id=active_role_id, is_active=True).first()
        
        return None
    
    def _check_role_permission(self, request, action):
        """
        Check if active role has specific permission for this model
        action: 'create', 'read', 'update', 'delete'
        """
        if request.user.is_superuser:
            return True
        
        active_role = self._get_active_role(request)
        if not active_role:
            return False
        
        try:
            content_type = ContentType.objects.get_for_model(self.model)
            role_perm = active_role.role_permissions.filter(
                content_type=content_type,
                is_active=True
            ).first()
            
            if not role_perm:
                return False
            
            if action == 'create':
                return role_perm.can_create
            elif action == 'read' or action == 'view':
                return role_perm.can_read
            elif action == 'update' or action == 'change':
                return role_perm.can_update
            elif action == 'delete':
                return role_perm.can_delete
            
        except ContentType.DoesNotExist:
            pass
        
        return False
    
    def has_module_permission(self, request):
        """Check if user can see this module in admin"""
        if request.user.is_superuser:
            return True
        
        # Check if active role has any permission for this model
        active_role = self._get_active_role(request)
        if not active_role:
            return False
        
        try:
            content_type = ContentType.objects.get_for_model(self.model)
            return active_role.role_permissions.filter(
                content_type=content_type,
                is_active=True
            ).exists()
        except ContentType.DoesNotExist:
            return False
    
    def has_view_permission(self, request, obj=None):
        """Check if user can view objects"""
        return self._check_role_permission(request, 'read')
    
    def has_add_permission(self, request):
        """Check if user can add new objects"""
        return self._check_role_permission(request, 'create')
    
    def has_change_permission(self, request, obj=None):
        """Check if user can change objects"""
        return self._check_role_permission(request, 'update')
    
    def has_delete_permission(self, request, obj=None):
        """Check if user can delete objects"""
        return self._check_role_permission(request, 'delete')
    
    def get_queryset(self, request):
        """Get queryset - can be overridden for row-level permissions"""
        qs = super().get_queryset(request)
        
        # Superuser can see all
        if request.user.is_superuser:
            return qs
        
        # Check if user has read permission
        if not self.has_view_permission(request):
            return qs.none()
        
        return qs
