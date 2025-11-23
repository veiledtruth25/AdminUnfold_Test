"""
Context processor untuk menyediakan data role ke semua template
"""


def role_context(request):
    """
    Menambahkan informasi role ke context template
    """
    context = {
        'current_role': None,
        'available_roles': [],
        'has_multiple_roles': False,
    }
    
    if request.user.is_authenticated and not request.user.is_superuser:
        # Get available roles untuk user
        user_roles = request.user.roles.filter(is_active=True)
        context['available_roles'] = user_roles
        context['has_multiple_roles'] = user_roles.count() > 1
        
        # Get current active role
        if hasattr(request, 'active_role') and request.active_role:
            context['current_role'] = request.active_role
        elif user_roles.exists():
            # Fallback ke role pertama jika middleware belum set
            context['current_role'] = user_roles.first()
    
    return context
