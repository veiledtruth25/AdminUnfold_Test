from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from unfold.admin import ModelAdmin
from unfold.forms import AdminPasswordChangeForm, UserChangeForm as UnfoldUserChangeForm, UserCreationForm as UnfoldUserCreationForm
from .models import User


class CustomUserCreationForm(UnfoldUserCreationForm):
    class Meta:
        model = User
        fields = ('username', 'email_addr')


class CustomUserChangeForm(UnfoldUserChangeForm):
    class Meta:
        model = User
        fields = '__all__'


@admin.register(User)
class UserAdmin(BaseUserAdmin, ModelAdmin):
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
            'fields': ('is_active', 'is_superuser', 'groups', 'user_permissions')
        }),
        ('Important Dates', {
            'fields': ('last_login', 'created_at', 'updated_at')
        }),
        ('Audit Info', {
            'fields': ('created_by', 'updated_by')
        }),
    )
    
    add_fieldsets = (
        ('Create New User', {
            'classes': ('wide',),
            'fields': ('username', 'email_addr', 'password1', 'password2', 'first_name', 'last_name', 'is_active', 'is_superuser'),
        }),
    )
    
    readonly_fields = ('created_at', 'updated_at', 'last_login')
    filter_horizontal = ('groups', 'user_permissions')
