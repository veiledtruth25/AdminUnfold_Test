from django.contrib import admin
from django.utils import timezone
from django.utils.html import format_html
from django.contrib.contenttypes.models import ContentType
from unfold.admin import ModelAdmin, TabularInline
from core.base_admin import RoleBasedModelAdmin
from .models import Role, RolePermission


class RolePermissionInline(TabularInline):
    """Inline untuk manage permissions dalam Role admin"""
    model = RolePermission
    extra = 1
    fields = ['content_type', 'can_create', 'can_read', 'can_update', 'can_delete', 'is_active']
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.select_related('content_type')


@admin.register(Role)
class RoleAdmin(RoleBasedModelAdmin, ModelAdmin):
    list_display = ['role_name', 'get_users_count', 'get_permissions_count', 'is_active', 'created_at', 'created_by']
    list_filter = ['is_active', 'created_at']
    search_fields = ['role_name', 'description']
    filter_horizontal = ['users']
    
    fieldsets = (
        ('Role Information', {
            'fields': ('role_name', 'description', 'is_active')
        }),
        ('Assign Users', {
            'fields': ('users',),
            'description': 'Select users who will have this role'
        }),
        ('Metadata', {
            'fields': ('created_by', 'created_at', 'updated_by', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    readonly_fields = ['created_by', 'created_at', 'updated_by', 'updated_at']
    
    inlines = [RolePermissionInline]
    
    def get_users_count(self, obj):
        count = obj.users.count()
        if count > 0:
            return format_html(
                '<span style="background-color: #007bff; color: white; padding: 3px 10px; border-radius: 3px; font-weight: bold;">{} user{}</span>',
                count,
                's' if count != 1 else ''
            )
        return format_html('<span style="color: #999;">No users</span>')
    get_users_count.short_description = 'Users'
    
    def get_permissions_count(self, obj):
        count = obj.role_permissions.filter(is_active=True).count()
        if count > 0:
            return format_html(
                '<span style="background-color: #28a745; color: white; padding: 3px 10px; border-radius: 3px; font-weight: bold;">{} permission{}</span>',
                count,
                's' if count != 1 else ''
            )
        return format_html('<span style="color: #dc3545;">No permissions</span>')
    get_permissions_count.short_description = 'Permissions'
    
    def save_model(self, request, obj, form, change):
        if not change:
            obj.created_by = request.user.username
            obj.created_at = timezone.now()
        else:
            obj.updated_by = request.user.username
            obj.updated_at = timezone.now()
        
        super().save_model(request, obj, form, change)
    
    def save_formset(self, request, form, formset, change):
        """Save inline permissions dengan metadata"""
        instances = formset.save(commit=False)
        
        for instance in instances:
            if not instance.pk:  # New instance
                instance.created_by = request.user.username
                instance.created_at = timezone.now()
            else:  # Updated instance
                instance.updated_by = request.user.username
                instance.updated_at = timezone.now()
            instance.save()
        
        formset.save_m2m()
        
        # Delete marked for deletion
        for obj in formset.deleted_objects:
            obj.delete()


# TIDAK mendaftarkan RolePermission sebagai admin terpisah
# karena sudah dihandle sebagai inline dalam RoleAdmin
# Jika sudah terdaftar sebelumnya, unregister
if admin.site.is_registered(RolePermission):
    admin.site.unregister(RolePermission)
