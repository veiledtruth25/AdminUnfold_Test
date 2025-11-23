from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import messages
from django.shortcuts import redirect, render
from django.http import HttpResponseForbidden
from roles.models import Role


@staff_member_required
def change_active_role(request, role_id):
    """
    View untuk mengganti active role di session
    """
    if request.method != 'POST':
        return HttpResponseForbidden("Method not allowed")
    
    try:
        # Cek apakah user punya akses ke role ini
        role = request.user.roles.filter(role_id=role_id, is_active=True).first()
        
        if not role:
            messages.error(request, "You don't have access to this role.")
            return redirect(request.META.get('HTTP_REFERER', '/admin/'))
        
        # Set active role di session
        request.session['active_role_id'] = role.role_id
        request.session['active_role_name'] = role.role_name
        
        messages.success(request, f"Active role changed to: {role.role_name}")
        
    except Exception as e:
        messages.error(request, f"Error changing role: {str(e)}")
    
    # Redirect kembali ke halaman sebelumnya
    return redirect(request.META.get('HTTP_REFERER', '/admin/'))


def home(request):
    """
    Default home page untuk root URL
    """
    return render(request, 'home.html')


def environment_callback(request):
    """
    Callback untuk menampilkan active role badge di Django Unfold
    """
    if not request.user.is_authenticated:
        return None
    
    if request.user.is_superuser:
        return ["Superuser", "success"]
    
    # Get active role from session
    active_role_name = request.session.get('active_role_name')
    
    if active_role_name:
        return [f"Role: {active_role_name.title()}", "info"]
    
    return ["No Active Role", "warning"]


def dashboard_callback(request, context):
    """
    Callback untuk inject role switcher ke dashboard
    """
    if request.user.is_authenticated and not request.user.is_superuser:
        user_roles = request.user.roles.filter(is_active=True)
        
        if user_roles.count() > 1:
            current_role = getattr(request, 'active_role', None) or user_roles.first()
            
            context['role_switcher'] = {
                'show': True,
                'current_role': current_role,
                'available_roles': user_roles,
            }
    
    return context
