# Role Switcher Feature

## Overview
Fitur untuk menampilkan current active role dan dropdown untuk mengganti role secara real-time di Django Admin. Role disimpan di session, bukan di database.

## Components Created

### 1. Middleware (`core/middleware/role_middleware.py`)
- Mengelola active role di session
- Otomatis set default role jika belum ada
- Validasi role yang masih valid untuk user
- Menyediakan `request.active_role` untuk mudah diakses

### 2. Context Processor (`core/context_processors/role_context.py`)
Menyediakan data ke semua template:
- `current_role`: Current active role object
- `available_roles`: QuerySet semua role yang dimiliki user
- `has_multiple_roles`: Boolean apakah user punya lebih dari 1 role

### 3. View (`core/views.py`)
- `change_active_role(request, role_id)`: Handler untuk change role
- Validasi user access ke role
- Update session dengan role baru
- Redirect kembali ke halaman sebelumnya

### 4. Template Override (`core/templates/admin/base_site.html`)
- Extends dari `unfold/layouts/base.html`
- Menampilkan role selector di pojok kanan atas
- Responsive design
- Dark mode support
- Hanya muncul jika user punya multiple roles

### 5. URL Configuration
```python
path('admin/change-role/<int:role_id>/', change_active_role, name='change_active_role')
```

## Usage

### Mengakses Current Active Role di View
```python
def my_view(request):
    if hasattr(request, 'active_role') and request.active_role:
        current_role = request.active_role
        print(f"Current role: {current_role.role_name}")
```

### Mengakses di Template
```html
{% if current_role %}
    <p>Current Role: {{ current_role.role_name }}</p>
{% endif %}

{% if has_multiple_roles %}
    <p>User has multiple roles</p>
{% endif %}

{% for role in available_roles %}
    <p>{{ role.role_name }}</p>
{% endfor %}
```

### Session Keys
- `active_role_id`: ID dari role yang sedang aktif
- `active_role_name`: Nama role yang sedang aktif (untuk quick access)

## Features

### 1. Role Selector Widget
- **Position**: Fixed di pojok kanan atas
- **Components**:
  - Current role badge dengan icon
  - Dropdown untuk switch role
  - Confirmation dialog sebelum switch

### 2. Automatic Role Management
- Auto-set ke role pertama jika belum ada active role
- Validasi role saat user login
- Clear session jika role tidak valid

### 3. Responsive Design
- Desktop: Fixed position di kanan atas
- Mobile: Full width dengan padding

### 4. Dark Mode Support
- Otomatis detect dark mode dari Unfold Admin
- Automatic color adjustment
- MutationObserver untuk real-time theme changes

## Security

1. **Access Control**: View menggunakan `@staff_member_required` decorator
2. **Validation**: Cek apakah user benar-benar punya akses ke role
3. **CSRF Protection**: Semua form menggunakan CSRF token
4. **Session-based**: Data disimpan di session, tidak permanent di database

## Installation & Setup

Sudah terintegrasi dengan setup berikut di `settings.py`:

```python
MIDDLEWARE = [
    # ... other middleware
    'core.middleware.RoleSessionMiddleware',
]

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'core' / 'templates'],
        'OPTIONS': {
            'context_processors': [
                # ... other context processors
                'core.context_processors.role_context',
            ],
        },
    },
]
```

## Testing

### Test Role Switching
1. Login dengan user yang punya multiple roles (doe atau abi)
2. Lihat role selector di pojok kanan atas
3. Pilih role berbeda dari dropdown
4. Confirm dialog
5. Page akan refresh dengan role baru

### Test Session Persistence
1. Switch role
2. Navigate ke halaman lain di admin
3. Current role tetap sama (persistent di session)
4. Logout dan login kembali = reset ke role pertama

## UI/UX Design

### Colors
- **Primary**: Blue (#3b82f6)
- **Badge**: Blue background, white text
- **Border**: Light gray (#e5e7eb)
- **Dark Mode**: Dark gray backgrounds (#1f2937, #374151)

### Interactions
1. Hover pada dropdown → border color berubah ke blue
2. Focus pada dropdown → blue shadow
3. Select role → confirmation dialog
4. Confirm → page refresh dengan flash message
5. Cancel → dropdown reset ke current role

## Future Enhancements

1. **Permission-based UI**: Hide/show admin menu items based on active role permissions
2. **Role History**: Track role switch history
3. **Role Switching Log**: Audit log untuk security
4. **API Endpoint**: REST API untuk role switching
5. **Role Presets**: Quick switch untuk role combinations yang sering digunakan

## Troubleshooting

### Role selector tidak muncul
- Pastikan user login dan bukan superuser
- Pastikan user punya lebih dari 1 role
- Check browser console untuk JavaScript errors

### Role tidak persist
- Check session configuration di settings.py
- Pastikan middleware terinstall dengan benar
- Clear browser cookies dan coba lagi

### Permission Error
- Pastikan user benar-benar assigned ke role tersebut
- Check `is_active` status dari role
- Verify RolePermission exists untuk role

## Dependencies

- Django 5.2.8+
- Django Unfold (Admin theme)
- PostgreSQL (untuk database)

## File Structure
```
core/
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
```
