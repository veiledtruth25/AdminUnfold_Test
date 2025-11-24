"""
Dynamic Navigation Builder berdasarkan Role Permissions

Module ini membangun struktur navigasi sidebar secara dinamis
berdasarkan permissions yang dimiliki role user.
"""
from django.urls import reverse
from django.contrib.contenttypes.models import ContentType
from roles.models import RolePermission


def get_navigation_for_role(role):
    """
    Generate navigation items berdasarkan permissions dari role.
    Hanya model yang bisa diakses (minimal permission read) yang akan muncul di navigasi.
    
    Args:
        role: Role instance
        
    Returns:
        list: Struktur navigasi untuk Unfold SIDEBAR
    """
    if not role:
        return []
    
    # Ambil semua permission aktif untuk role ini
    permissions = role.role_permissions.filter(
        is_active=True,
        can_read=True  # Minimal harus bisa read untuk muncul di navigasi
    ).select_related('content_type')
    
    # Kelompokkan permissions berdasarkan app
    apps = {}
    for perm in permissions:
        app_label = perm.content_type.app_label
        model_name = perm.content_type.model
        
        if app_label not in apps:
            apps[app_label] = []
        
        # Tambah model ke group app
        apps[app_label].append({
            'model': model_name,
            'content_type': perm.content_type,
            'permission': perm
        })
    
    # Build struktur navigasi
    navigation = []
    
    # Konfigurasi app dengan title dan icon yang proper
    app_configs = {
        'users': {
            'title': 'Manajemen User',
            'icon': 'people',
            'models': {
                'user': {
                    'title': 'Users',
                    'icon': 'person',
                }
            }
        },
        'roles': {
            'title': 'Manajemen Role',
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
    }
    
    # Build navigasi untuk setiap app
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
            
            # Ambil konfigurasi model atau gunakan default
            model_config = app_config['models'].get(model_name, {
                'title': model_name.replace('_', ' ').title(),
                'icon': 'description',
            })
            
            # Build URL changelist
            try:
                url = reverse(f"admin:{app_label}_{model_name}_changelist")
                
                items.append({
                    "title": model_config['title'],
                    "icon": model_config['icon'],
                    "link": url,
                })
            except Exception:
                # Skip jika URL tidak bisa di-reverse (model mungkin tidak registered di admin)
                continue
        
        # Hanya tambahkan app section jika ada items
        if items:
            navigation.append({
                "title": app_config['title'],
                "separator": True,
                "items": items,
            })
    
    return navigation


def get_navigation_for_user(user):
    """
    Generate navigation items berdasarkan active role user.
    
    Args:
        user: User instance
        
    Returns:
        list: Struktur navigasi untuk Unfold SIDEBAR
    """
    if not user or not user.is_authenticated:
        return []
    
    # Superuser mendapat navigasi lengkap
    if user.is_superuser:
        return get_superuser_navigation()
    
    # Ambil active role user
    user_roles = user.roles.filter(is_active=True)
    
    if not user_roles.exists():
        return []
    
    # Ambil role pertama (atau bisa dari session)
    active_role = user_roles.first()
    
    return get_navigation_for_role(active_role)


def get_superuser_navigation():
    """
    Generate navigasi lengkap untuk superuser.
    Superuser bisa akses semua model yang registered di admin.
    
    Returns:
        list: Struktur navigasi lengkap
    """
    from django.apps import apps
    from django.contrib.admin.sites import site as admin_site
    
    navigation = []
    
    # Kelompokkan models berdasarkan app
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
    
    # Konfigurasi apps
    app_configs = {
        'users': {
            'title': 'Manajemen User',
            'icon': 'people',
        },
        'roles': {
            'title': 'Manajemen Role',
            'icon': 'security',
        },
    }
    
    # Build struktur navigasi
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
    Generate navigasi berdasarkan current request.
    
    Function ini dipanggil dari UNFOLD['SIDEBAR']['navigation']
    callback untuk generate navigasi dinamis.
    
    Args:
        request: HttpRequest object
        
    Returns:
        list: Struktur navigasi untuk Unfold SIDEBAR
    """
    if not request.user or not request.user.is_authenticated:
        return []
    
    # Superuser mendapat navigasi lengkap
    if request.user.is_superuser:
        return get_superuser_navigation()
    
    # Ambil active role dari request (di-set oleh middleware)
    active_role = getattr(request, 'active_role', None)
    
    if not active_role:
        # Try ambil dari user's roles
        user_roles = request.user.roles.filter(is_active=True)
        if user_roles.exists():
            active_role = user_roles.first()
    
    if active_role:
        return get_navigation_for_role(active_role)
    
    return []
