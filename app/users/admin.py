"""
Admin configuration untuk User model dengan Unfold theme
"""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.shortcuts import redirect
from django.utils import timezone
from unfold.admin import ModelAdmin
from unfold.forms import AdminPasswordChangeForm, UserChangeForm as UnfoldUserChangeForm, UserCreationForm as UnfoldUserCreationForm
from core.base_admin import RoleBasedModelAdmin
from .models import User


class CustomUserCreationForm(UnfoldUserCreationForm):
    """Form untuk membuat user baru dengan Unfold styling"""
    class Meta:
        model = User
        fields = ('username', 'email_addr', 'first_name', 'last_name', 'user_addr')


class CustomUserChangeForm(UnfoldUserChangeForm):
    """Form untuk mengubah user dengan Unfold styling"""
    class Meta:
        model = User
        fields = '__all__'


@admin.register(User)
class UserAdmin(BaseUserAdmin, RoleBasedModelAdmin, ModelAdmin):
    """
    Admin untuk User model dengan role-based permissions.
    Inherit dari:
    - BaseUserAdmin: Untuk fungsionalitas user admin Django
    - RoleBasedModelAdmin: Untuk role-based permission checking
    - ModelAdmin: Untuk Unfold theme styling
    """
    form = CustomUserChangeForm
    add_form = CustomUserCreationForm
    change_password_form = AdminPasswordChangeForm
    
    list_display = ('username', 'email_addr', 'first_name', 'last_name', 'is_active', 'is_superuser', 'created_at')
    list_filter = ('is_active', 'is_superuser', 'created_at')
    search_fields = ('username', 'email_addr', 'first_name', 'last_name')
    ordering = ('-created_at',)
    
    fieldsets = (
        ('Informasi User', {
            'fields': ('username', 'email_addr', 'password')
        }),
        ('Data Pribadi', {
            'fields': ('first_name', 'last_name', 'user_addr')
        }),
        ('Permissions', {
            'fields': ('is_active', 'is_superuser')
        }),
        ('Tanggal Penting', {
            'fields': ('last_login', 'created_at', 'updated_at')
        }),
        ('Audit Trail', {
            'fields': ('created_by', 'updated_by')
        }),
    )
    
    add_fieldsets = (
        ('Informasi User', {
            'classes': ('wide',),
            'fields': ('username', 'email_addr', 'password1', 'password2'),
        }),
        ('Data Pribadi', {
            'classes': ('wide',),
            'fields': ('first_name', 'last_name', 'user_addr'),
        }),
        ('Permissions', {
            'classes': ('wide',),
            'fields': ('is_active', 'is_superuser'),
        }),
    )
    
    readonly_fields = ('created_at', 'updated_at', 'last_login', 'created_by', 'updated_by')
    
    def save_model(self, request, obj, form, change):
        """
        Override save_model untuk menambahkan audit trail.
        Mencatat siapa yang membuat/mengubah user dan kapan.
        """
        if not change:
            # Saat create user baru
            obj.created_by = request.user.username
        else:
            # Saat update user
            obj.updated_by = request.user.username
            obj.updated_at = timezone.now()
        
        super().save_model(request, obj, form, change)
    
    def response_add(self, request, obj, post_url_continue=None):
        """
        Override redirect setelah add user.
        Redirect ke list view jika klik "Save" biasa.
        """
        if '_continue' not in request.POST and '_addanother' not in request.POST:
            return redirect('admin:users_user_changelist')
        return super().response_add(request, obj, post_url_continue)
    
    def response_change(self, request, obj):
        """
        Override redirect setelah change user.
        Redirect ke list view jika klik "Save" biasa.
        """
        if '_continue' not in request.POST and '_addanother' not in request.POST and '_saveasnew' not in request.POST:
            return redirect('admin:users_user_changelist')
        return super().response_change(request, obj)
