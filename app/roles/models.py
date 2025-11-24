"""
Model Role dan RolePermission untuk sistem Role-Based Access Control (RBAC)
"""
from django.db import models
from django.utils import timezone
from django.contrib.contenttypes.models import ContentType
from users.models import User


class Role(models.Model):
    """
    Model Role untuk mengelompokkan users dan permissions.
    Satu user bisa memiliki multiple roles.
    """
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
        """Mengambil semua permission aktif untuk role ini"""
        return self.role_permissions.filter(is_active=True)
    
    def has_module_permission(self, app_label, model_name):
        """Cek apakah role punya permission untuk suatu module"""
        return self.role_permissions.filter(
            content_type__app_label=app_label,
            content_type__model=model_name,
            is_active=True
        ).exists()
    
    def can_add(self, app_label, model_name):
        """Cek apakah role bisa add/create data"""
        return self.role_permissions.filter(
            content_type__app_label=app_label,
            content_type__model=model_name,
            can_create=True,
            is_active=True
        ).exists()
    
    def can_view(self, app_label, model_name):
        """Cek apakah role bisa view/read data"""
        return self.role_permissions.filter(
            content_type__app_label=app_label,
            content_type__model=model_name,
            can_read=True,
            is_active=True
        ).exists()
    
    def can_change(self, app_label, model_name):
        """Cek apakah role bisa change/update data"""
        return self.role_permissions.filter(
            content_type__app_label=app_label,
            content_type__model=model_name,
            can_update=True,
            is_active=True
        ).exists()
    
    def can_delete_model(self, app_label, model_name):
        """Cek apakah role bisa delete data"""
        return self.role_permissions.filter(
            content_type__app_label=app_label,
            content_type__model=model_name,
            can_delete=True,
            is_active=True
        ).exists()


class RolePermission(models.Model):
    """
    Model Permission untuk setiap Role.
    Menggunakan ContentType untuk reference ke model Django secara dinamis.
    Sistem CRUD (Create, Read, Update, Delete) untuk setiap model.
    """
    permission_id = models.BigAutoField(primary_key=True)
    
    role = models.ForeignKey(
        Role,
        on_delete=models.CASCADE,
        related_name='role_permissions'
    )
    
    # Menggunakan ContentType untuk reference ke model Django
    content_type = models.ForeignKey(
        ContentType,
        on_delete=models.CASCADE,
        help_text="Pilih model/module untuk permission ini"
    )
    
    # CRUD Permissions
    can_create = models.BooleanField(
        default=False,
        verbose_name="Bisa Menambah",
        help_text="Bisa membuat data baru"
    )
    can_read = models.BooleanField(
        default=True,
        verbose_name="Bisa Melihat",
        help_text="Bisa melihat/membaca data"
    )
    can_update = models.BooleanField(
        default=False,
        verbose_name="Bisa Mengubah",
        help_text="Bisa mengubah data yang ada"
    )
    can_delete = models.BooleanField(
        default=False,
        verbose_name="Bisa Menghapus",
        help_text="Bisa menghapus data"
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
        unique_together = ['role', 'content_type']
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
        """Mengambil nama model dari content_type"""
        return self.content_type.model
    
    @property
    def app_label(self):
        """Mengambil app label dari content_type"""
        return self.content_type.app_label
    
    def get_permission_summary(self):
        """
        Mengambil summary permissions dalam format yang mudah dibaca.
        
        Returns:
            str: Summary dengan format "✓ Add | ✗ View | ✓ Change | ✗ Delete"
        """
        perms = []
        if self.can_create: perms.append('✓ Tambah')
        else: perms.append('✗ Tambah')
        
        if self.can_read: perms.append('✓ Lihat')
        else: perms.append('✗ Lihat')
        
        if self.can_update: perms.append('✓ Ubah')
        else: perms.append('✗ Ubah')
        
        if self.can_delete: perms.append('✓ Hapus')
        else: perms.append('✗ Hapus')
        
        return ' | '.join(perms)
