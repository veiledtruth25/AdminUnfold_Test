from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from django.shortcuts import redirect
from unfold.admin import ModelAdmin
from unfold.forms import AdminPasswordChangeForm, UserChangeForm as UnfoldUserChangeForm, UserCreationForm as UnfoldUserCreationForm
from core.base_admin import RoleBasedModelAdmin
from .models import User


class CustomUserCreationForm(UnfoldUserCreationForm):
    class Meta:
        model = User
        fields = ('username', 'email_addr', 'first_name', 'last_name', 'user_addr')


class CustomUserChangeForm(UnfoldUserChangeForm):
    class Meta:
        model = User
        fields = '__all__'


@admin.register(User)
class UserAdmin(BaseUserAdmin, RoleBasedModelAdmin, ModelAdmin):
    form = CustomUserChangeForm
    add_form = CustomUserCreationForm
    change_password_form = AdminPasswordChangeForm
    
    list_display = ('username', 'email_addr', 'first_name', 'last_name', 'is_active', 'is_superuser', 'created_at')
    list_filter = ('is_active', 'is_superuser', 'created_at')
    search_fields = ('username', 'email_addr', 'first_name', 'last_name')
    ordering = ('-created_at',)
    
    fieldsets = (
        ('User Information', {
            'fields': ('username', 'email_addr', 'password')
        }),
        ('Personal Info', {
            'fields': ('first_name', 'last_name', 'user_addr')
        }),
        ('Permissions', {
            'fields': ('is_active', 'is_superuser')
        }),
        ('Important Dates', {
            'fields': ('last_login', 'created_at', 'updated_at')
        }),
        ('Audit Info', {
            'fields': ('created_by', 'updated_by')
        }),
    )
    
    add_fieldsets = (
        ('User Information', {
            'classes': ('wide',),
            'fields': ('username', 'email_addr', 'password1', 'password2'),
        }),
        ('Personal Info', {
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
        if not change:  # Jika create user baru
            obj.created_by = request.user.username
        else:  # Jika update user
            obj.updated_by = request.user.username
            from django.utils import timezone
            obj.updated_at = timezone.now()
        super().save_model(request, obj, form, change)
    
    def response_add(self, request, obj, post_url_continue=None):
        """Override untuk mengatur redirect setelah add"""
        if '_continue' not in request.POST and '_addanother' not in request.POST:
            # Jika klik "Save" (bukan "Save and continue" atau "Save and add another")
            return redirect('admin:users_user_changelist')
        return super().response_add(request, obj, post_url_continue)
    
    def response_change(self, request, obj):
        """Override untuk mengatur redirect setelah change"""
        if '_continue' not in request.POST and '_addanother' not in request.POST and '_saveasnew' not in request.POST:
            # Jika klik "Save" (bukan "Save and continue" atau lainnya)
            return redirect('admin:users_user_changelist')
        return super().response_change(request, obj)
