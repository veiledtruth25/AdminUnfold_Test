"""
Dynamic Navigation Builder based on Role Permissions
"""
from django.urls import reverse
from django.contrib.contenttypes.models import ContentType
from roles.models import RolePermission


def get_navigation_for_role(role):
    """
    Generate navigation items based on role's permissions
    
    Args:
        role: Role instance
        
    Returns:
        list: Navigation structure for Unfold SIDEBAR
    """
    if not role:
        return []
    
    # Get all active permissions for this role
    permissions = role.role_permissions.filter(
        is_active=True,
        can_read=True  # At least need read permission to see in navigation
    ).select_related('content_type')
    
    # Group permissions by app
    apps = {}
    for perm in permissions:
        app_label = perm.content_type.app_label
        model_name = perm.content_type.model
        
        if app_label not in apps:
            apps[app_label] = []
        
        # Add model to app group
        apps[app_label].append({
            'model': model_name,
            'content_type': perm.content_type,
            'permission': perm
        })
    
    # Build navigation structure
    navigation = []
    
    # Define app configurations with proper titles and icons
    app_configs = {
        'users': {
            'title': 'User Management',
            'icon': 'people',
            'models': {
                'user': {
                    'title': 'Users',
                    'icon': 'person',
                }
            }
        },
        'roles': {
            'title': 'Role Management',
            'icon': 'security',
            'models': {
                'role': {
                    'title': 'Roles',
                    'icon': 'admin_panel_settings',
                },
                'rolepermission': {
                    'title': 'Role Permissions',
                    'icon': 'lock',
                }
            }
        },
        # Add more app configurations as needed
    }
    
    # Build navigation for each app
    for app_label, models in apps.items():
        app_config = app_configs.get(app_label, {
            'title': app_label.replace('_', ' ').title(),
            'icon': 'folder',
            'models': {}
        })
        
        items = []
        for model_info in models:
            model_name = model_info['model']
            content_type = model_info['content_type']
            
            # Get model config or use defaults
            model_config = app_config['models'].get(model_name, {
                'title': model_name.replace('_', ' ').title(),
                'icon': 'description',
            })
            
            # Build changelist URL
            try:
                url = reverse(f"admin:{app_label}_{model_name}_changelist")
                
                items.append({
                    "title": model_config['title'],
                    "icon": model_config['icon'],
                    "link": url,
                })
            except Exception:
                # Skip if URL cannot be reversed (model might not be registered in admin)
                continue
        
        # Only add app section if it has items
        if items:
            navigation.append({
                "title": app_config['title'],
                "separator": True,
                "items": items,
            })
    
    return navigation


def get_navigation_for_user(user):
    """
    Generate navigation items based on user's active role
    
    Args:
        user: User instance
        
    Returns:
        list: Navigation structure for Unfold SIDEBAR
    """
    if not user or not user.is_authenticated:
        return []
    
    # Superuser gets all navigation
    if user.is_superuser:
        return get_superuser_navigation()
    
    # Get user's active role
    user_roles = user.roles.filter(is_active=True)
    
    if not user_roles.exists():
        return []
    
    # Get first active role (or you could get from session)
    active_role = user_roles.first()
    
    return get_navigation_for_role(active_role)


def get_superuser_navigation():
    """
    Generate full navigation for superuser
    
    Returns:
        list: Complete navigation structure
    """
    from django.apps import apps
    from django.contrib.admin.sites import site as admin_site
    
    navigation = []
    
    # Group models by app
    app_dict = {}
    
    for model, model_admin in admin_site._registry.items():
        app_label = model._meta.app_label
        model_name = model._meta.model_name
        
        if app_label not in app_dict:
            app_dict[app_label] = []
        
        try:
            url = reverse(f"admin:{app_label}_{model_name}_changelist")
            app_dict[app_label].append({
                'name': model_name,
                'url': url,
                'verbose_name': model._meta.verbose_name_plural,
            })
        except Exception:
            continue
    
    # Define app configurations
    app_configs = {
        'users': {
            'title': 'User Management',
            'icon': 'people',
        },
        'roles': {
            'title': 'Role Management',
            'icon': 'security',
        },
    }
    
    # Build navigation structure
    for app_label, models in app_dict.items():
        app_config = app_configs.get(app_label, {
            'title': app_label.replace('_', ' ').title(),
            'icon': 'folder',
        })
        
        items = []
        for model_info in models:
            items.append({
                "title": model_info['verbose_name'],
                "icon": "description",
                "link": model_info['url'],
            })
        
        if items:
            navigation.append({
                "title": app_config['title'],
                "separator": True,
                "items": items,
            })
    
    return navigation


def get_navigation_for_request(request):
    """
    Generate navigation based on current request
    
    This function should be called from UNFOLD['SIDEBAR']['navigation']
    callback to generate dynamic navigation.
    
    Args:
        request: HttpRequest object
        
    Returns:
        list: Navigation structure for Unfold SIDEBAR
    """
    if not request.user or not request.user.is_authenticated:
        return []
    
    # Superuser gets full navigation
    if request.user.is_superuser:
        return get_superuser_navigation()
    
    # Get active role from request (set by middleware)
    active_role = getattr(request, 'active_role', None)
    
    if not active_role:
        # Try to get from user's roles
        user_roles = request.user.roles.filter(is_active=True)
        if user_roles.exists():
            active_role = user_roles.first()
    
    if active_role:
        return get_navigation_for_role(active_role)
    
    return []
