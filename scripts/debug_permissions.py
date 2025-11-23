"""
Debug script untuk test permission system
Run: python manage.py shell < scripts/debug_permissions.py
"""
from users.models import User
from roles.models import Role, RolePermission
from django.contrib.contenttypes.models import ContentType

print("\n" + "=" * 60)
print("DEBUG PERMISSION SYSTEM")
print("=" * 60)

# Test user john (staff role)
try:
    john = User.objects.get(username='john')
    print(f"\n👤 User: {john.username}")
    print(f"   Is Active: {john.is_active}")
    print(f"   Is Superuser: {john.is_superuser}")
    print(f"   Is Staff: {john.is_staff}")
    
    # Get roles
    roles = john.roles.filter(is_active=True)
    print(f"\n   Roles: {[r.role_name for r in roles]}")
    
    # Get permissions
    for role in roles:
        print(f"\n   📂 Role: {role.role_name}")
        perms = role.role_permissions.filter(is_active=True)
        for perm in perms:
            print(f"      - {perm.content_type.model}: ", end="")
            actions = []
            if perm.can_create: actions.append("Create")
            if perm.can_read: actions.append("Read")
            if perm.can_update: actions.append("Update")
            if perm.can_delete: actions.append("Delete")
            print(", ".join(actions))
    
    # Test permissions
    print("\n   🔐 Permission Tests:")
    
    test_perms = [
        ('users.view_user', 'View User'),
        ('users.add_user', 'Add User'),
        ('users.change_user', 'Change User'),
        ('users.delete_user', 'Delete User'),
        ('roles.view_role', 'View Role'),
        ('roles.add_role', 'Add Role'),
    ]
    
    for perm, label in test_perms:
        has_perm = john.has_perm(perm)
        icon = "✅" if has_perm else "❌"
        print(f"      {icon} {label}: {has_perm}")
    
    # Test module perms
    print("\n   📦 Module Permission Tests:")
    for app in ['users', 'roles']:
        has_perm = john.has_module_perms(app)
        icon = "✅" if has_perm else "❌"
        print(f"      {icon} {app}: {has_perm}")
    
except User.DoesNotExist:
    print("❌ User 'john' not found")
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)

# Test user doe (admin role)
try:
    doe = User.objects.get(username='doe')
    print(f"\n👤 User: {doe.username}")
    print(f"   Is Active: {doe.is_active}")
    print(f"   Is Superuser: {doe.is_superuser}")
    print(f"   Is Staff: {doe.is_staff}")
    
    # Get roles
    roles = doe.roles.filter(is_active=True)
    print(f"\n   Roles: {[r.role_name for r in roles]}")
    
    # Get permissions
    for role in roles:
        print(f"\n   📂 Role: {role.role_name}")
        perms = role.role_permissions.filter(is_active=True)
        for perm in perms:
            print(f"      - {perm.content_type.model}: ", end="")
            actions = []
            if perm.can_create: actions.append("Create")
            if perm.can_read: actions.append("Read")
            if perm.can_update: actions.append("Update")
            if perm.can_delete: actions.append("Delete")
            print(", ".join(actions))
    
    # Test permissions
    print("\n   🔐 Permission Tests:")
    
    test_perms = [
        ('users.view_user', 'View User'),
        ('users.add_user', 'Add User'),
        ('users.change_user', 'Change User'),
        ('users.delete_user', 'Delete User'),
        ('roles.view_role', 'View Role'),
        ('roles.add_role', 'Add Role'),
    ]
    
    for perm, label in test_perms:
        has_perm = doe.has_perm(perm)
        icon = "✅" if has_perm else "❌"
        print(f"      {icon} {label}: {has_perm}")
    
    # Test module perms
    print("\n   📦 Module Permission Tests:")
    for app in ['users', 'roles']:
        has_perm = doe.has_module_perms(app)
        icon = "✅" if has_perm else "❌"
        print(f"      {icon} {app}: {has_perm}")
    
except User.DoesNotExist:
    print("❌ User 'doe' not found")
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)
print("✨ DEBUG COMPLETED")
print("=" * 60 + "\n")
