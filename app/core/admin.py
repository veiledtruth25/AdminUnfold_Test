from django.contrib import admin
from django.contrib.auth.models import Group

# Unregister default Group model dari Django
admin.site.unregister(Group)
