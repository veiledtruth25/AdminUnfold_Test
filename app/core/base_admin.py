"""
Base ModelAdmin dengan Role-Based Permission Checking

Class ini digunakan sebagai parent class untuk semua ModelAdmin
yang membutuhkan role-based permission checking.
"""
from django.contrib import admin
from django.contrib.contenttypes.models import ContentType


class RoleBasedModelAdmin(admin.ModelAdmin):
    """
    Base ModelAdmin yang menggunakan active role untuk permission checking.
    Setiap ModelAdmin yang inherit dari class ini akan otomatis menggunakan
    sistem role-based permissions.
    """
    
    def _get_active_role(self, request):
        """
        Mengambil role aktif user dari session atau request.
        Active role menentukan permission apa yang dimiliki user saat ini.
        """
        if hasattr(request, 'active_role'):
            return request.active_role
        
        if request.user.is_authenticated and not request.user.is_superuser:
            active_role_id = request.session.get('active_role_id')
            if active_role_id:
                return request.user.roles.filter(role_id=active_role_id, is_active=True).first()
        
        return None
    
    def _check_role_permission(self, request, action):
        """
        Cek apakah active role memiliki permission spesifik untuk model ini.
        
        Args:
            request: HttpRequest object
            action: Tipe aksi yang akan dicek ('create', 'read', 'update', 'delete')
        
        Returns:
            bool: True jika user punya permission, False jika tidak
        """
        # Superuser selalu punya semua permission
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
            
            # Map action ke field permission yang sesuai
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
        """
        Cek apakah user bisa melihat module ini di admin sidebar.
        Module hanya tampil jika user punya minimal satu permission untuk model ini.
        """
        if request.user.is_superuser:
            return True
        
        # Cek apakah active role punya permission untuk model ini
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
        """Cek apakah user bisa melihat/membaca data"""
        return self._check_role_permission(request, 'read')
    
    def has_add_permission(self, request):
        """Cek apakah user bisa menambah data baru"""
        return self._check_role_permission(request, 'create')
    
    def has_change_permission(self, request, obj=None):
        """Cek apakah user bisa mengubah data"""
        return self._check_role_permission(request, 'update')
    
    def has_delete_permission(self, request, obj=None):
        """Cek apakah user bisa menghapus data"""
        return self._check_role_permission(request, 'delete')
    
    def get_queryset(self, request):
        """
        Mengambil queryset untuk ditampilkan di list view.
        Bisa di-override untuk implementasi row-level permissions.
        """
        qs = super().get_queryset(request)
        
        # Superuser bisa melihat semua data
        if request.user.is_superuser:
            return qs
        
        # Cek apakah user punya permission read
        if not self.has_view_permission(request):
            return qs.none()
        
        return qs
