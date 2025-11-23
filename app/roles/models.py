from django.db import models
from django.utils import timezone
from django.contrib.contenttypes.models import ContentType
from users.models import User


class Role(models.Model):
    role_id = models.BigAutoField(primary_key=True)
    role_name = models.CharField(max_length=150, unique=True)
    description = models.TextField(blank=True, null=True)

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(default=timezone.now)
    created_by = models.CharField(max_length=150, blank=True, null=True)
    updated_at = models.DateTimeField(blank=True, null=True)
    updated_by = models.CharField(max_length=150, blank=True, null=True)

    users = models.ManyToManyField(
        User,
        related_name="roles",
        blank=True,
    )

    class Meta:
        db_table = "mst_role"
        verbose_name = "Role"
        verbose_name_plural = "Roles"

    def __str__(self):
        return self.role_name
    
    def get_all_permissions(self):
        """Get all permissions for this role"""
        return self.role_permissions.filter(is_active=True)
    
    def has_module_permission(self, app_label, model_name):
        """Check if role has any permission for a module"""
        return self.role_permissions.filter(
            content_type__app_label=app_label,
            content_type__model=model_name,
            is_active=True
        ).exists()
    
    def can_add(self, app_label, model_name):
        """Check if role can add/create"""
        return self.role_permissions.filter(
            content_type__app_label=app_label,
            content_type__model=model_name,
            can_create=True,
            is_active=True
        ).exists()
    
    def can_view(self, app_label, model_name):
        """Check if role can view/read"""
        return self.role_permissions.filter(
            content_type__app_label=app_label,
            content_type__model=model_name,
            can_read=True,
            is_active=True
        ).exists()
    
    def can_change(self, app_label, model_name):
        """Check if role can change/update"""
        return self.role_permissions.filter(
            content_type__app_label=app_label,
            content_type__model=model_name,
            can_update=True,
            is_active=True
        ).exists()
    
    def can_delete_model(self, app_label, model_name):
        """Check if role can delete"""
        return self.role_permissions.filter(
            content_type__app_label=app_label,
            content_type__model=model_name,
            can_delete=True,
            is_active=True
        ).exists()


class RolePermission(models.Model):
    """
    Permission model yang menggunakan ContentType untuk reference ke model Django
    Ini lebih proper dan mengikuti standar Django
    """
    permission_id = models.BigAutoField(primary_key=True)
    
    role = models.ForeignKey(
        Role,
        on_delete=models.CASCADE,
        related_name='role_permissions'
    )
    
    # Menggunakan ContentType untuk reference ke model
    content_type = models.ForeignKey(
        ContentType,
        on_delete=models.CASCADE,
        help_text="Select the model/module for this permission"
    )
    
    # CRUD Permissions
    can_create = models.BooleanField(
        default=False,
        verbose_name="Can Add",
        help_text="Can create new records"
    )
    can_read = models.BooleanField(
        default=True,
        verbose_name="Can View",
        help_text="Can view/read records"
    )
    can_update = models.BooleanField(
        default=False,
        verbose_name="Can Change",
        help_text="Can update existing records"
    )
    can_delete = models.BooleanField(
        default=False,
        verbose_name="Can Delete",
        help_text="Can delete records"
    )
    
    is_active = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(default=timezone.now)
    created_by = models.CharField(max_length=150, blank=True, null=True)
    updated_at = models.DateTimeField(blank=True, null=True)
    updated_by = models.CharField(max_length=150, blank=True, null=True)

    class Meta:
        db_table = "role_permissions"
        verbose_name = "Role Permission"
        verbose_name_plural = "Role Permissions"
        unique_together = ['role', 'content_type']  # One permission per role per model
        ordering = ['role', 'content_type']

    def __str__(self):
        perms = []
        if self.can_create: perms.append('Create')
        if self.can_read: perms.append('Read')
        if self.can_update: perms.append('Update')
        if self.can_delete: perms.append('Delete')
        
        return f"{self.role.role_name} - {self.content_type.model} ({', '.join(perms)})"
    
    @property
    def model_name(self):
        """Get the model name"""
        return self.content_type.model
    
    @property
    def app_label(self):
        """Get the app label"""
        return self.content_type.app_label
    
    def get_permission_summary(self):
        """Get human-readable permission summary"""
        perms = []
        if self.can_create: perms.append('✓ Add')
        else: perms.append('✗ Add')
        
        if self.can_read: perms.append('✓ View')
        else: perms.append('✗ View')
        
        if self.can_update: perms.append('✓ Change')
        else: perms.append('✗ Change')
        
        if self.can_delete: perms.append('✓ Delete')
        else: perms.append('✗ Delete')
        
        return ' | '.join(perms)
