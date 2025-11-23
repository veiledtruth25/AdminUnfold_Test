"""
Setup sample data script
Run: python manage.py shell < scripts/setup_sample_data.py
"""
from users.models import User
from roles.models import Role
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

def assign_user_roles():
    """Assign users ke roles"""
    
    user_role_mapping = {
        'john': ['staff'],
        'doe': ['admin', 'staff'],
        'abi': ['manager', 'admin'],
    }
    
    print("\n" + "=" * 60)
    print("STEP 3: Assigning Users to Roles")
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
    assign_user_roles()
    
    print("\n" + "=" * 60)
    print("✨ SETUP COMPLETED SUCCESSFULLY!")
    print("=" * 60)
    print("\n📝 Login credentials:")
    print("   Username: john, doe, or abi")
    print("   Password: password123")
    print("\n" + "=" * 60 + "\n")
    
except Exception as e:
    print(f"\n❌ Unexpected Error: {e}")
    import traceback
    traceback.print_exc()
