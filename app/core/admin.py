"""
Konfigurasi admin untuk menghilangkan Group model default dari Django
"""
from django.contrib import admin
from django.contrib.auth.models import Group

# Menghapus registrasi model Group bawaan Django karena menggunakan sistem Role custom
admin.site.unregister(Group)
