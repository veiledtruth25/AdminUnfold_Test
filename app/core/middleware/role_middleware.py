"""
Middleware untuk mengelola active role di session
"""
from roles.models import Role


class RoleSessionMiddleware:
    """
    Middleware untuk:
    1. Set default active role jika belum ada di session
    2. Memastikan user selalu punya active role yang valid
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        # Process request
        if request.user.is_authenticated and not request.user.is_superuser:
            # Get user's roles
            user_roles = request.user.roles.filter(is_active=True)
            
            if user_roles.exists():
                # Check if user has active_role_id in session
                active_role_id = request.session.get('active_role_id')
                
                # Validate active role
                if active_role_id:
                    try:
                        # Check if role still exists and user still has access
                        active_role = user_roles.get(role_id=active_role_id)
                    except Role.DoesNotExist:
                        # Role tidak valid, set ke role pertama
                        active_role = user_roles.first()
                        request.session['active_role_id'] = active_role.role_id
                        request.session['active_role_name'] = active_role.role_name
                else:
                    # Belum ada active role, set ke role pertama
                    active_role = user_roles.first()
                    request.session['active_role_id'] = active_role.role_id
                    request.session['active_role_name'] = active_role.role_name
                
                # Set active role ke request untuk mudah diakses
                request.active_role = active_role
            else:
                # User tidak punya role, clear session
                request.session.pop('active_role_id', None)
                request.session.pop('active_role_name', None)
                request.active_role = None
        else:
            request.active_role = None
        
        response = self.get_response(request)
        return response
