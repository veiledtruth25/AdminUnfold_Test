"""
Setup sample data script
Run: python manage.py shell < scripts/setup_sample_data.py
"""
from users.models import User
from roles.models import Role, RolePermission
from django.contrib.contenttypes.models import ContentType
from django.utils import timezone

def create_users():
    """Membuat sample users"""
    
    users_data = [
        {
            'username': 'john',
            'email_addr': 'john@example.com',
            'first_name': 'John',
            'last_name': 'Smith',
            'password': 'password123',
            'is_active': True,
            'is_superuser': False,
        },
        {
            'username': 'doe',
            'email_addr': 'doe@example.com',
            'first_name': 'Doe',
            'last_name': 'Johnson',
            'password': 'password123',
            'is_active': True,
            'is_superuser': False,
        },
        {
            'username': 'abi',
            'email_addr': 'abi@example.com',
            'first_name': 'Abi',
            'last_name': 'Williams',
            'password': 'password123',
            'is_active': True,
            'is_superuser': False,
        },
    ]
    
    print("=" * 60)
    print("STEP 1: Creating Sample Users")
    print("=" * 60)
    
    created_users = []
    
    for user_data in users_data:
        username = user_data['username']
        
        try:
            if User.objects.filter(username=username).exists():
                print(f"⚠️  User '{username}' already exists. Skipping...")
                user = User.objects.get(username=username)
                created_users.append(user)
                continue
            
            password = user_data.pop('password')
            user = User(**user_data)
            user.set_password(password)
            user.created_by = 'system'
            user.created_at = timezone.now()
            user.save()
            
            created_users.append(user)
            print(f"✅ User '{username}' created successfully!")
        except Exception as e:
            print(f"❌ Error creating user '{username}': {e}")
            continue
    
    print(f"\n📊 Total Users: {len(created_users)}")
    return created_users

def create_roles():
    """Membuat sample roles"""
    
    roles_data = [
        {
            'role_name': 'staff',
            'description': 'Staff role with basic permissions',
            'is_active': True,
        },
        {
            'role_name': 'admin',
            'description': 'Administrator role with elevated permissions',
            'is_active': True,
        },
        {
            'role_name': 'manager',
            'description': 'Manager role with management permissions',
            'is_active': True,
        },
    ]
    
    print("\n" + "=" * 60)
    print("STEP 2: Creating Sample Roles")
    print("=" * 60)
    
    created_roles = []
    
    for role_data in roles_data:
        role_name = role_data['role_name']
        
        try:
            if Role.objects.filter(role_name=role_name).exists():
                print(f"⚠️  Role '{role_name}' already exists. Skipping...")
                role = Role.objects.get(role_name=role_name)
                created_roles.append(role)
                continue
            
            role = Role(**role_data)
            role.created_by = 'system'
            role.created_at = timezone.now()
            role.save()
            
            created_roles.append(role)
            print(f"✅ Role '{role_name}' created successfully!")
        except Exception as e:
            print(f"❌ Error creating role '{role_name}': {e}")
            continue
    
    print(f"\n📊 Total Roles: {len(created_roles)}")
    return created_roles

def assign_role_permissions():
    """Assign permissions ke roles menggunakan RolePermission model"""
    
    print("\n" + "=" * 60)
    print("STEP 3: Assigning Permissions to Roles")
    print("=" * 60)
    
    # Get content types untuk User dan Role models
    try:
        user_content_type = ContentType.objects.get_for_model(User)
        role_content_type = ContentType.objects.get_for_model(Role)
    except Exception as e:
        print(f"❌ Error getting content types: {e}")
        return
    
    # Define permissions untuk setiap role
    # Format: {'role_name': [{'content_type': ct, 'can_create': bool, 'can_read': bool, ...}]}
    role_permissions = {
        'staff': [
            {
                'content_type': user_content_type,
                'can_create': False,
                'can_read': True,
                'can_update': False,
                'can_delete': False,
            },
            {
                'content_type': role_content_type,
                'can_create': False,
                'can_read': True,
                'can_update': False,
                'can_delete': False,
            },
        ],
        'admin': [
            {
                'content_type': user_content_type,
                'can_create': True,
                'can_read': True,
                'can_update': True,
                'can_delete': True,
            },
            {
                'content_type': role_content_type,
                'can_create': True,
                'can_read': True,
                'can_update': True,
                'can_delete': True,
            },
        ],
        'manager': [
            {
                'content_type': user_content_type,
                'can_create': True,
                'can_read': True,
                'can_update': True,
                'can_delete': True,
            },
            {
                'content_type': role_content_type,
                'can_create': True,
                'can_read': True,
                'can_update': True,
                'can_delete': True,
            },
        ],
    }
    
    for role_name, permissions in role_permissions.items():
        print(f"\n🔑 {role_name.upper()}:")
        
        try:
            role = Role.objects.get(role_name=role_name)
            
            # Clear existing permissions for this role
            RolePermission.objects.filter(role=role).delete()
            
            for perm_data in permissions:
                content_type = perm_data['content_type']
                model_name = content_type.model.upper()
                
                print(f"   📂 Module: {model_name}")
                
                try:
                    # Create or update permission
                    role_permission, created = RolePermission.objects.update_or_create(
                        role=role,
                        content_type=content_type,
                        defaults={
                            'can_create': perm_data['can_create'],
                            'can_read': perm_data['can_read'],
                            'can_update': perm_data['can_update'],
                            'can_delete': perm_data['can_delete'],
                            'is_active': True,
                            'created_by': 'system',
                            'created_at': timezone.now(),
                        }
                    )
                    
                    # Show assigned permissions
                    perms = []
                    if perm_data['can_create']: perms.append('Create')
                    if perm_data['can_read']: perms.append('Read')
                    if perm_data['can_update']: perms.append('Update')
                    if perm_data['can_delete']: perms.append('Delete')
                    
                    print(f"      ✅ {', '.join(perms)} permissions assigned")
                    
                except Exception as e:
                    print(f"      ❌ Error assigning permission for '{model_name}': {e}")
            
        except Role.DoesNotExist:
            print(f"   ❌ Role '{role_name}' not found")
        except Exception as e:
            print(f"   ❌ Error assigning permissions to role '{role_name}': {e}")
    
    # Summary
    print("\n" + "=" * 60)
    print("PERMISSIONS SUMMARY")
    print("=" * 60)
    
    for role_name in role_permissions.keys():
        try:
            role = Role.objects.get(role_name=role_name)
            perms = RolePermission.objects.filter(role=role, is_active=True)
            
            print(f"\n🔑 {role_name.upper()}:")
            
            if perms.exists():
                for perm in perms:
                    model_name = perm.content_type.model.upper()
                    perm_list = []
                    if perm.can_create: perm_list.append('Create')
                    if perm.can_read: perm_list.append('Read')
                    if perm.can_update: perm_list.append('Update')
                    if perm.can_delete: perm_list.append('Delete')
                    
                    print(f"   📂 {model_name}: {', '.join(perm_list)}")
            else:
                print("   ⚠️  No permissions assigned")
                
        except Role.DoesNotExist:
            print(f"\n🔑 {role_name.upper()}: Role not found")
        except Exception as e:
            print(f"\n🔑 {role_name.upper()}: Error - {e}")

def assign_user_roles():
    """Assign users ke roles"""
    
    user_role_mapping = {
        'john': ['staff'],
        'doe': ['admin', 'staff'],
        'abi': ['manager', 'admin'],
    }
    
    print("\n" + "=" * 60)
    print("STEP 4: Assigning Users to Roles")
    print("=" * 60)
    
    for username, role_names in user_role_mapping.items():
        print(f"\n👤 {username.upper()}:")
        
        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            print(f"   ❌ User not found")
            continue
        except Exception as e:
            print(f"   ❌ Error getting user: {e}")
            continue
        
        for role_name in role_names:
            try:
                role = Role.objects.get(role_name=role_name)
                
                if user in role.users.all():
                    print(f"   ⚠️  Already in '{role_name}'")
                else:
                    role.users.add(user)
                    print(f"   ✅ Added to '{role_name}'")
                    
            except Role.DoesNotExist:
                print(f"   ❌ Role '{role_name}' not found")
            except Exception as e:
                print(f"   ❌ Error assigning role '{role_name}': {e}")
    
    print("\n" + "=" * 60)
    print("FINAL SUMMARY")
    print("=" * 60)
    
    for username, role_names in user_role_mapping.items():
        try:
            user = User.objects.get(username=username)
            actual_roles = [role.role_name for role in user.roles.all()]
            print(f"👤 {username:<10} → {', '.join(actual_roles) if actual_roles else 'No roles'}")
        except User.DoesNotExist:
            print(f"👤 {username:<10} → User not found")
        except Exception as e:
            print(f"👤 {username:<10} → Error: {e}")

# Main execution
try:
    print("\n" + "🚀" * 30)
    print("SAMPLE DATA SETUP")
    print("🚀" * 30)
    
    users = create_users()
    roles = create_roles()
    assign_role_permissions()
    assign_user_roles()
    
    print("\n" + "=" * 60)
    print("✨ SETUP COMPLETED SUCCESSFULLY!")
    print("=" * 60)
    print("\n📝 Login credentials:")
    print("   Username: john, doe, or abi")
    print("   Password: password123")
    print("\n📋 Role Permissions:")
    print("   • Staff   : Read-only access to Users & Roles")
    print("   • Admin   : Full access (Create, Read, Update, Delete) to Users & Roles")
    print("   • Manager : Full access (Create, Read, Update, Delete) to Users & Roles")
    print("\n" + "=" * 60 + "\n")
    
except Exception as e:
    print(f"\n❌ Unexpected Error: {e}")
    import traceback
    traceback.print_exc()
