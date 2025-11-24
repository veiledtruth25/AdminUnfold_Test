"""
Konfigurasi URL routing untuk project core
"""
from django.contrib import admin
from django.urls import path
from core.views import change_active_role, home

urlpatterns = [
    path('', home, name='home'),
    path('admin/change-role/<int:role_id>/', change_active_role, name='change_active_role'),
    path('admin/', admin.site.urls),
]
