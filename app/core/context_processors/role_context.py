"""
Context processor untuk menyediakan data role ke semua template

Context processor ini membuat informasi role tersedia di semua template
tanpa perlu pass data secara manual di setiap view.
"""


def role_context(request):
    """
    Menambahkan informasi role ke context template.
    
    Data yang disediakan:
    - current_role: Role yang sedang aktif
    - available_roles: List semua role yang dimiliki user
    - has_multiple_roles: Boolean apakah user punya lebih dari 1 role
    
    Args:
        request: HttpRequest object
    
    Returns:
        dict: Context dictionary dengan informasi role
    """
    context = {
        'current_role': None,
        'available_roles': [],
        'has_multiple_roles': False,
    }
    
    # Proses hanya untuk user yang login dan bukan superuser
    if request.user.is_authenticated and not request.user.is_superuser:
        # Ambil semua role aktif user
        user_roles = request.user.roles.filter(is_active=True)
        context['available_roles'] = user_roles
        context['has_multiple_roles'] = user_roles.count() > 1
        
        # Ambil current active role
        if hasattr(request, 'active_role') and request.active_role:
            context['current_role'] = request.active_role
        elif user_roles.exists():
            # Fallback ke role pertama jika middleware belum set
            context['current_role'] = user_roles.first()
    
    return context
