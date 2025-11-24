"""
Custom Admin Site dengan Role-Based Permission
"""
from django.contrib.admin import AdminSite
from django.contrib.contenttypes.models import ContentType


class RoleBasedAdminSite(AdminSite):
    """
    Custom Admin Site yang menggunakan active role untuk permission checking
    """
    
    def has_permission(self, request):
        """
        Check if user has permission to access admin
        """
        return request.user.is_active and (request.user.is_staff or request.user.is_superuser)
    
    def _get_active_role(self, request):
        """Get active role from session or request"""
        if hasattr(request, 'active_role'):
            return request.active_role
        
        if request.user.is_authenticated and not request.user.is_superuser:
            active_role_id = request.session.get('active_role_id')
            if active_role_id:
                return request.user.roles.filter(role_id=active_role_id, is_active=True).first()
        
        return None
    
    def get_app_list(self, request, app_label=None):
        """
        Return a sorted list of all the installed apps that have been
        registered in this site, filtered by active role permissions.
        """
        app_dict = self._build_app_dict(request, app_label)
        
        # Sort apps alphabetically
        app_list = sorted(app_dict.values(), key=lambda x: x['name'].lower())
        
        # Filter by active role permissions if not superuser
        if not request.user.is_superuser:
            active_role = self._get_active_role(request)
            
            if active_role:
                filtered_app_list = []
                
                for app in app_list:
                    filtered_models = []
                    
                    for model_dict in app.get('models', []):
                        # Check if role has any permission for this model
                        if self._role_has_model_permission(active_role, model_dict):
                            # Update permission flags based on role
                            model_dict = self._update_model_permissions(active_role, model_dict)
                            filtered_models.append(model_dict)
                    
                    # Only include app if it has accessible models
                    if filtered_models:
                        app['models'] = filtered_models
                        filtered_app_list.append(app)
                
                return filtered_app_list
        
        return app_list
    
    def _role_has_model_permission(self, role, model_dict):
        """Check if role has any permission for this model"""
        if not role:
            return False
        
        # Extract app_label and model_name from model_dict
        object_name = model_dict.get('object_name', '').lower()
        
        # Try to find content type
        try:
            # Get the actual model class
            from django.apps import apps
            
            for app_label, app_config in apps.app_configs.items():
                for model_name, model_class in app_config.models.items():
                    if model_class.__name__.lower() == object_name:
                        # Check if role has permission for this model
                        content_type = ContentType.objects.get_for_model(model_class)
                        return role.role_permissions.filter(
                            content_type=content_type,
                            is_active=True
                        ).exists()
        except:
            pass
        
        return False
    
    def _update_model_permissions(self, role, model_dict):
        """Update model permissions based on role"""
        if not role:
            return model_dict
        
        object_name = model_dict.get('object_name', '').lower()
        
        try:
            from django.apps import apps
            
            for app_label, app_config in apps.app_configs.items():
                for model_name, model_class in app_config.models.items():
                    if model_class.__name__.lower() == object_name:
                        content_type = ContentType.objects.get_for_model(model_class)
                        role_perm = role.role_permissions.filter(
                            content_type=content_type,
                            is_active=True
                        ).first()
                        
                        if role_perm:
                            # Update permission flags
                            model_dict['add_url'] = model_dict.get('add_url') if role_perm.can_create else None
                            model_dict['change_url'] = model_dict.get('change_url') if role_perm.can_update else None
                            
                            # Update perms dict
                            if 'perms' in model_dict:
                                model_dict['perms']['add'] = role_perm.can_create
                                model_dict['perms']['change'] = role_perm.can_update
                                model_dict['perms']['delete'] = role_perm.can_delete
                                model_dict['perms']['view'] = role_perm.can_read
                        
                        break
        except:
            pass
        
        return model_dict


# Create custom admin site instance
admin_site = RoleBasedAdminSite(name='admin')
