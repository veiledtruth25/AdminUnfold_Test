// Toggle role switcher modal
function toggleRoleSwitcher() {
    const modal = document.getElementById('roleSwitcherModal');
    if (modal) {
        modal.classList.toggle('hidden');
    }
}

// Select and switch role
function selectRole(roleId, currentRoleId) {
    // If clicking current role, just close the modal
    if (roleId === currentRoleId) {
        toggleRoleSwitcher();
        return;
    }
    
    // Directly switch role without confirmation
    switchRole(roleId);
}

// Switch role function
function switchRole(roleId) {
    const form = document.createElement('form');
    form.method = 'POST';
    form.action = '/admin/change-role/' + roleId + '/';
    
    const csrfInput = document.createElement('input');
    csrfInput.type = 'hidden';
    csrfInput.name = 'csrfmiddlewaretoken';
    csrfInput.value = getCsrfToken();
    
    form.appendChild(csrfInput);
    document.body.appendChild(form);
    form.submit();
}

// Get CSRF token
function getCsrfToken() {
    const token = document.querySelector('[name=csrfmiddlewaretoken]');
    if (token) return token.value;
    
    const cookie = document.cookie.split(';').find(c => c.trim().startsWith('csrftoken='));
    return cookie ? cookie.split('=')[1] : '';
}

// Make environment badge clickable
function attachRoleSwitcherToEnvBadge() {
    // Try multiple selectors to find the environment badge
    const selectors = [
        '.environment',
        '[class*="environment"]',
        '[class*="badge"]',
        'header [class*="flex"] [class*="text"]',
        'header span',
        'nav span'
    ];
    
    for (const selector of selectors) {
        const elements = document.querySelectorAll(selector);
        elements.forEach(el => {
            const text = el.textContent.trim();
            // Check if element contains "Role:" text
            if (text.includes('Role:') || text.includes('role:')) {
                if (!el.classList.contains('role-switcher-clickable')) {
                    el.style.cursor = 'pointer';
                    el.style.transition = 'all 0.2s ease';
                    el.classList.add('role-switcher-clickable');
                    
                    el.addEventListener('click', function(e) {
                        e.preventDefault();
                        e.stopPropagation();
                        toggleRoleSwitcher();
                    });
                    
                    el.addEventListener('mouseenter', function() {
                        this.style.transform = 'scale(1.05)';
                        this.style.opacity = '0.8';
                    });
                    
                    el.addEventListener('mouseleave', function() {
                        this.style.transform = 'scale(1)';
                        this.style.opacity = '1';
                    });
                    
                    console.log('Role switcher attached to environment badge');
                    return true;
                }
            }
        });
    }
    return false;
}

// Listen for DOM changes and attach click handler
document.addEventListener('DOMContentLoaded', function() {
    // Try immediately
    setTimeout(attachRoleSwitcherToEnvBadge, 100);
    setTimeout(attachRoleSwitcherToEnvBadge, 500);
    setTimeout(attachRoleSwitcherToEnvBadge, 1000);
    
    // Use MutationObserver as fallback
    const observer = new MutationObserver(function() {
        if (attachRoleSwitcherToEnvBadge()) {
            observer.disconnect();
        }
    });
    
    observer.observe(document.body, {
        childList: true,
        subtree: true
    });
    
    // Close modal on ESC key
    document.addEventListener('keydown', function(e) {
        if (e.key === 'Escape') {
            const modal = document.getElementById('roleSwitcherModal');
            if (modal && !modal.classList.contains('hidden')) {
                toggleRoleSwitcher();
            }
        }
    });
});
