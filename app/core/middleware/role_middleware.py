"""
Middleware untuk mengelola active role di session

Middleware ini memastikan setiap user dengan multiple roles
selalu memiliki satu active role di session mereka.
"""
from roles.models import Role


class RoleSessionMiddleware:
    """
    Middleware untuk:
    1. Set default active role jika user belum punya di session
    2. Validate active role masih valid (role masih exist dan user masih punya akses)
    3. Menyediakan active_role di request object untuk kemudahan akses
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        """
        Dijalankan untuk setiap request yang masuk.
        Menghandle role session sebelum view dijalankan.
        """
        # Proses hanya untuk user yang login dan bukan superuser
        if request.user.is_authenticated and not request.user.is_superuser:
            # Ambil semua role aktif user
            user_roles = request.user.roles.filter(is_active=True)
            
            if user_roles.exists():
                # Cek apakah user punya active_role_id di session
                active_role_id = request.session.get('active_role_id')
                
                # Validasi active role
                if active_role_id:
                    try:
                        # Cek apakah role masih exist dan user masih punya akses
                        active_role = user_roles.get(role_id=active_role_id)
                    except Role.DoesNotExist:
                        # Role tidak valid, set ke role pertama user
                        active_role = user_roles.first()
                        request.session['active_role_id'] = active_role.role_id
                        request.session['active_role_name'] = active_role.role_name
                else:
                    # User belum punya active role, set ke role pertama
                    active_role = user_roles.first()
                    request.session['active_role_id'] = active_role.role_id
                    request.session['active_role_name'] = active_role.role_name
                
                # Set active role ke request untuk mudah diakses di views/templates
                request.active_role = active_role
            else:
                # User tidak punya role sama sekali, clear session
                request.session.pop('active_role_id', None)
                request.session.pop('active_role_name', None)
                request.active_role = None
        else:
            # Superuser atau anonymous user tidak perlu active role
            request.active_role = None
        
        response = self.get_response(request)
        return response
