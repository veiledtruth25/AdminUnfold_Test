# Fix Permission System

## Problem
User biasa (non-superuser) mendapat error "You don't have permission to view or edit anything" karena Django Admin menggunakan default permission system, sedangkan kita menggunakan custom RolePermission system.

## Solution

### 1. Custom Authentication Backend
Created: `core/backends/role_permission_backend.py`

Backend ini override method-method permission dari Django untuk menggunakan RolePermission model:
- `has_perm()` - Check individual permission
- `has_module_perms()` - Check module-level permission
- `get_user_permissions()` - Get all user permissions
- `get_all_permissions()` - Get complete permission set

### 2. User Model Enhancement
Updated: `users/models.py`

Added methods:
- `has_perm(perm, obj=None)` - Override untuk custom permission check
- `has_module_perms(app_label)` - Override untuk custom module permission check

### 3. Settings Configuration
Updated: `core/settings.py`

Added:
```python
AUTHENTICATION_BACKENDS = [
    'core.backends.RolePermissionBackend',
]
```

## How It Works

### Permission Format
Django uses format: `app_label.action_model`
- Example: `users.add_user`, `roles.change_role`

### Permission Mapping
Our custom backend maps Django permissions to RolePermission:
- `add_*` → `can_create`
- `view_*` → `can_read`
- `change_*` → `can_update`
- `delete_*` → `can_delete`

### Flow
1. User tries to access Django Admin
2. Django calls `has_module_perms('users')` or `has_module_perms('roles')`
3. Custom backend checks if user has any RolePermission for that app
4. If yes, user can see the module in admin
5. When user tries specific action, Django calls `has_perm('users.add_user')`
6. Custom backend checks RolePermission for that specific action
7. Return True/False based on RolePermission settings

## Testing

### Run Debug Script
```bash
python manage.py shell < scripts/debug_permissions.py
```

This will show:
- User roles
- All permissions per role
- Permission test results
- Module permission test results

### Expected Results

#### User: john (staff role)
- ✅ View User: True
- ❌ Add User: False
- ❌ Change User: False
- ❌ Delete User: False
- ✅ View Role: True
- ❌ Add Role: False
- ✅ users module: True (has view permission)
- ✅ roles module: True (has view permission)

#### User: doe (admin role)
- ✅ View User: True
- ✅ Add User: True
- ✅ Change User: True
- ✅ Delete User: True
- ✅ View Role: True
- ✅ Add Role: True
- ✅ users module: True (full access)
- ✅ roles module: True (full access)

### Manual Testing
1. **Restart Django server/container**
2. **Login as john** (staff role)
   - Should see Users and Roles in menu
   - Can only view, cannot add/edit/delete
3. **Login as doe** (admin role)
   - Should see Users and Roles in menu
   - Can add/edit/delete
4. **Switch role** using role selector
   - Permissions should update accordingly

## Files Structure
```
core/
├── backends/
│   ├── __init__.py
│   └── role_permission_backend.py
├── middleware/
│   ├── __init__.py
│   └── role_middleware.py
├── context_processors/
│   ├── __init__.py
│   └── role_context.py
├── templates/
│   └── admin/
│       └── base_site.html
├── views.py
├── urls.py
└── settings.py

users/
└── models.py (updated with has_perm methods)

scripts/
├── setup_sample_data.py
└── debug_permissions.py (new)
```

## Important Notes

### Superuser Bypass
Superuser always returns True for all permissions (standard Django behavior)

### Session-based Role
Active role is stored in session:
- `session['active_role_id']`
- `session['active_role_name']`

### Multiple Roles
If user has multiple roles, permissions are combined (OR logic):
- User has permission if ANY of their roles has that permission

### Performance
- Permissions are checked on-demand (not cached)
- For production, consider adding caching layer
- Current implementation queries database each time

## Troubleshooting

### Still getting permission error
1. Check if RolePermission exists for the role
2. Check if RolePermission.is_active = True
3. Check if Role.is_active = True
4. Run debug script to verify permissions
5. Clear session and login again

### Role selector not showing
1. Check if user has multiple roles
2. Check if middleware is installed
3. Check if context processor is installed
4. Check browser console for errors

### Permissions not updating after role change
1. Clear browser cache
2. Logout and login again
3. Check session data in database

## Future Improvements

1. **Permission Caching**
   - Cache permissions in session after login
   - Clear cache on role change

2. **Granular Permissions**
   - Object-level permissions
   - Field-level permissions
   - Custom permissions beyond CRUD

3. **Permission Groups**
   - Group similar permissions
   - Apply permission templates

4. **Audit Logging**
   - Log permission checks
   - Track denied access attempts
   - Monitor permission usage

5. **Permission UI**
   - Visual permission matrix
   - Drag-and-drop permission assignment
   - Permission preview before save
