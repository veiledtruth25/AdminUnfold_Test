"""
Custom Admin Site dengan Role-Based Permission System
"""
from django.contrib.admin import AdminSite
from django.contrib.contenttypes.models import ContentType


class RoleBasedAdminSite(AdminSite):
    """
    Admin Site yang menggunakan active role untuk pengecekan permission.
    Berbeda dengan Django admin default yang menggunakan user permissions,
    sistem ini menggunakan role-based permissions yang lebih fleksibel.
    """
    
    def has_permission(self, request):
        """
        Cek apakah user memiliki akses ke admin panel.
        User harus aktif dan memiliki status staff atau superuser.
        """
        return request.user.is_active and (request.user.is_staff or request.user.is_superuser)
    
    def _get_active_role(self, request):
        """
        Mengambil role aktif dari session atau request.
        Role aktif menentukan permission apa saja yang dimiliki user.
        """
        if hasattr(request, 'active_role'):
            return request.active_role
        
        if request.user.is_authenticated and not request.user.is_superuser:
            active_role_id = request.session.get('active_role_id')
            if active_role_id:
                return request.user.roles.filter(role_id=active_role_id, is_active=True).first()
        
        return None
    
    def get_app_list(self, request, app_label=None):
        """
        Mengembalikan daftar aplikasi yang terinstall dan terdaftar di admin,
        difilter berdasarkan permission dari active role.
        Superuser akan melihat semua aplikasi dan model.
        """
        app_dict = self._build_app_dict(request, app_label)
        
        # Urutkan apps secara alfabetis
        app_list = sorted(app_dict.values(), key=lambda x: x['name'].lower())
        
        # Filter berdasarkan permission role jika bukan superuser
        if not request.user.is_superuser:
            active_role = self._get_active_role(request)
            
            if active_role:
                filtered_app_list = []
                
                for app in app_list:
                    filtered_models = []
                    
                    for model_dict in app.get('models', []):
                        # Cek apakah role punya permission untuk model ini
                        if self._role_has_model_permission(active_role, model_dict):
                            # Update flag permission berdasarkan role
                            model_dict = self._update_model_permissions(active_role, model_dict)
                            filtered_models.append(model_dict)
                    
                    # Hanya tampilkan app jika ada model yang bisa diakses
                    if filtered_models:
                        app['models'] = filtered_models
                        filtered_app_list.append(app)
                
                return filtered_app_list
        
        return app_list
    
    def _role_has_model_permission(self, role, model_dict):
        """
        Cek apakah role memiliki permission untuk model tertentu.
        Mengembalikan True jika role punya minimal satu permission (CRUD) untuk model.
        """
        if not role:
            return False
        
        # Ekstrak informasi model dari model_dict
        object_name = model_dict.get('object_name', '').lower()
        
        try:
            from django.apps import apps
            
            # Cari model class yang sesuai
            for app_label, app_config in apps.app_configs.items():
                for model_name, model_class in app_config.models.items():
                    if model_class.__name__.lower() == object_name:
                        # Cek apakah role punya permission untuk model ini
                        content_type = ContentType.objects.get_for_model(model_class)
                        return role.role_permissions.filter(
                            content_type=content_type,
                            is_active=True
                        ).exists()
        except:
            pass
        
        return False
    
    def _update_model_permissions(self, role, model_dict):
        """
        Update permission flags pada model berdasarkan role permission.
        Mengatur apakah user bisa add, view, change, atau delete.
        """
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
                            # Update URL dan permission flags
                            model_dict['add_url'] = model_dict.get('add_url') if role_perm.can_create else None
                            model_dict['change_url'] = model_dict.get('change_url') if role_perm.can_update else None
                            
                            # Update dictionary permissions
                            if 'perms' in model_dict:
                                model_dict['perms']['add'] = role_perm.can_create
                                model_dict['perms']['change'] = role_perm.can_update
                                model_dict['perms']['delete'] = role_perm.can_delete
                                model_dict['perms']['view'] = role_perm.can_read
                        
                        break
        except:
            pass
        
        return model_dict


# Instance custom admin site yang akan digunakan di seluruh aplikasi
admin_site = RoleBasedAdminSite(name='admin')
