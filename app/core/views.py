"""
Views untuk menangani role switching dan halaman utama
"""
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import messages
from django.shortcuts import redirect, render
from django.http import HttpResponseForbidden
from roles.models import Role


@staff_member_required
def change_active_role(request, role_id):
    """
    View untuk mengganti active role di session.
    Memungkinkan user dengan multiple roles untuk switch role secara dinamis.
    
    Args:
        request: HttpRequest object
        role_id: ID dari role yang akan diaktifkan
    """
    if request.method != 'POST':
        return HttpResponseForbidden("Method not allowed")
    
    try:
        # Validasi apakah user memiliki akses ke role ini
        role = request.user.roles.filter(role_id=role_id, is_active=True).first()
        
        if not role:
            messages.error(request, "Anda tidak memiliki akses ke role ini.")
            return redirect(request.META.get('HTTP_REFERER', '/admin/'))
        
        # Set active role di session
        request.session['active_role_id'] = role.role_id
        request.session['active_role_name'] = role.role_name
        
        messages.success(request, f"Role aktif berhasil diganti ke: {role.role_name}")
        
    except Exception as e:
        messages.error(request, f"Error saat mengganti role: {str(e)}")
    
    # Redirect kembali ke halaman sebelumnya
    return redirect(request.META.get('HTTP_REFERER', '/admin/'))


def home(request):
    """
    Halaman default untuk root URL.
    Menampilkan landing page atau redirect ke admin.
    """
    return render(request, 'home.html')


def environment_callback(request):
    """
    Callback untuk menampilkan badge active role di Django Unfold header.
    Badge ini membantu user mengetahui role mana yang sedang aktif.
    
    Returns:
        list: [label, badge_type] atau None
    """
    if not request.user.is_authenticated:
        return None
    
    if request.user.is_superuser:
        return ["Superuser", "success"]
    
    # Ambil nama role aktif dari session
    active_role_name = request.session.get('active_role_name')
    
    if active_role_name:
        return [f"Role: {active_role_name.title()}", "info"]
    
    return ["Tidak Ada Role Aktif", "warning"]


def dashboard_callback(request, context):
    """
    Callback untuk inject role switcher ke dashboard.
    Menambahkan UI role switcher jika user memiliki multiple roles.
    
    Args:
        request: HttpRequest object
        context: Dictionary context yang akan di-pass ke template
    
    Returns:
        dict: Updated context dengan informasi role switcher
    """
    if request.user.is_authenticated and not request.user.is_superuser:
        user_roles = request.user.roles.filter(is_active=True)
        
        # Hanya tampilkan role switcher jika user punya lebih dari 1 role
        if user_roles.count() > 1:
            current_role = getattr(request, 'active_role', None) or user_roles.first()
            
            context['role_switcher'] = {
                'show': True,
                'current_role': current_role,
                'available_roles': user_roles,
            }
    
    return context
