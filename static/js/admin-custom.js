/**
 * AgroTrade Admin - Custom JavaScript
 * Modern SaaS Dashboard Interactions
 */

(function() {
    'use strict';

    // =========================================================================
    // INITIALIZATION
    // =========================================================================

    document.addEventListener('DOMContentLoaded', function() {
        initDashboardCounters();
        initToastNotifications();
        initTableRowClicks();
        initSearchEnhancement();
        addQuickActions();
        initSidebarHoverEffects();
    });

    // =========================================================================
    // ANIMATED COUNTERS ON DASHBOARD
    // =========================================================================

    function initDashboardCounters() {
        const counters = document.querySelectorAll('.small-box .inner h3, .info-box-number');
        
        counters.forEach(counter => {
            const target = parseInt(counter.textContent.replace(/[^0-9]/g, ''));
            if (isNaN(target)) return;
            
            const duration = 1500;
            const start = 0;
            const startTime = performance.now();
            
            function updateCounter(currentTime) {
                const elapsed = currentTime - startTime;
                const progress = Math.min(elapsed / duration, 1);
                
                // Ease out cubic
                const eased = 1 - Math.pow(1 - progress, 3);
                const current = Math.floor(start + (target - start) * eased);
                
                counter.textContent = current.toLocaleString();
                
                if (progress < 1) {
                    requestAnimationFrame(updateCounter);
                } else {
                    counter.textContent = target.toLocaleString();
                }
            }
            
            requestAnimationFrame(updateCounter);
        });
    }

    // =========================================================================
    // TOAST NOTIFICATIONS
    // =========================================================================

    function initToastNotifications() {
        // Auto-dismiss Django messages after 5 seconds
        const messages = document.querySelectorAll('.alert-dismissible');
        
        messages.forEach(message => {
            // Add slide-in animation
            message.style.animation = 'slideInRight 0.4s ease forwards';
            
            setTimeout(() => {
                message.style.animation = 'slideOutRight 0.3s ease forwards';
                setTimeout(() => message.remove(), 300);
            }, 5000);
        });

        // Add click to dismiss
        document.querySelectorAll('.alert .close, .alert .btn-close').forEach(btn => {
            btn.addEventListener('click', function(e) {
                const alert = this.closest('.alert');
                alert.style.animation = 'slideOutRight 0.3s ease forwards';
                setTimeout(() => alert.remove(), 300);
            });
        });
    }

    // =========================================================================
    // CLICKABLE TABLE ROWS
    // =========================================================================

    function initTableRowClicks() {
        document.querySelectorAll('table tbody tr').forEach(row => {
            const link = row.querySelector('a');
            if (link && !row.querySelector('.btn, button, input, select')) {
                row.style.cursor = 'pointer';
                row.addEventListener('click', function(e) {
                    if (e.target.tagName === 'A' || e.target.tagName === 'BUTTON' || 
                        e.target.tagName === 'INPUT' || e.target.tagName === 'SELECT') {
                        return;
                    }
                    window.location = link.href;
                });
            }
        });
    }

    // =========================================================================
    // SEARCH ENHANCEMENT
    // =========================================================================

    function initSearchEnhancement() {
        const searchInput = document.querySelector('#search-input, .navbar-search input');
        
        if (searchInput) {
            // Add keyboard shortcut indicator
            const shortcut = document.createElement('kbd');
            shortcut.style.cssText = `
                position: absolute;
                right: 12px;
                top: 50%;
                transform: translateY(-50%);
                background: #F1F5F9;
                color: #94A3B8;
                padding: 2px 6px;
                border-radius: 4px;
                font-size: 0.625rem;
                font-weight: 600;
                pointer-events: none;
            `;
            shortcut.textContent = '⌘K';
            searchInput.parentElement.style.position = 'relative';
            searchInput.parentElement.appendChild(shortcut);
            
            // Keyboard shortcut: Ctrl+K to focus search
            document.addEventListener('keydown', function(e) {
                if ((e.metaKey || e.ctrlKey) && e.key === 'k') {
                    e.preventDefault();
                    searchInput.focus();
                }
            });
            
            // Hide shortcut when typing
            searchInput.addEventListener('focus', () => shortcut.style.display = 'none');
            searchInput.addEventListener('blur', () => {
                if (!searchInput.value) shortcut.style.display = '';
            });
        }
    }

    // =========================================================================
    // QUICK ACTION BUTTONS
    // =========================================================================

    function addQuickActions() {
        // Only on admin index/dashboard
        const contentHeader = document.querySelector('.content-header .container-fluid');
        if (!contentHeader) return;
        
        const quickActions = document.createElement('div');
        quickActions.className = 'd-flex gap-2 mt-2 mt-md-0';
        quickActions.innerHTML = `
            <a href="/admin/users/user/add/" class="btn btn-sm btn-primary">
                <i class="fas fa-user-plus mr-1"></i> Add User
            </a>
            <a href="/admin/products/product/add/" class="btn btn-sm btn-success">
                <i class="fas fa-plus mr-1"></i> Add Product
            </a>
            <a href="/" class="btn btn-sm btn-outline-secondary" target="_blank">
                <i class="fas fa-external-link-alt mr-1"></i> View Site
            </a>
        `;
        
        const headerRow = contentHeader.querySelector('.row');
        if (headerRow) {
            const col = headerRow.querySelector('.col-sm-6:last-child');
            if (col) {
                col.appendChild(quickActions);
            }
        }
    }

    // =========================================================================
    // SIDEBAR HOVER EFFECTS
    // =========================================================================

    function initSidebarHoverEffects() {
        const sidebarLinks = document.querySelectorAll('.nav-sidebar .nav-link');
        
        sidebarLinks.forEach(link => {
            link.addEventListener('mouseenter', function() {
                const icon = this.querySelector('i');
                if (icon) {
                    icon.style.transform = 'scale(1.15)';
                    icon.style.transition = 'transform 0.2s ease';
                }
            });
            
            link.addEventListener('mouseleave', function() {
                const icon = this.querySelector('i');
                if (icon) {
                    icon.style.transform = 'scale(1)';
                }
            });
        });
    }

    // =========================================================================
    // CONFIRMATION DIALOG ENHANCEMENT
    // =========================================================================

    // Override default confirm with styled version
    const originalConfirm = window.confirm;
    window.confirm = function(message) {
        // Use SweetAlert-like style if available, otherwise use native
        return originalConfirm(message);
    };

    // =========================================================================
    // ADD CSS ANIMATIONS
    // =========================================================================

    const style = document.createElement('style');
    style.textContent = `
        @keyframes slideInRight {
            from { opacity: 0; transform: translateX(30px); }
            to { opacity: 1; transform: translateX(0); }
        }
        
        @keyframes slideOutRight {
            from { opacity: 1; transform: translateX(0); }
            to { opacity: 0; transform: translateX(30px); }
        }
        
        @keyframes fadeInUp {
            from { opacity: 0; transform: translateY(10px); }
            to { opacity: 1; transform: translateY(0); }
        }
        
        .card {
            animation: fadeInUp 0.4s ease forwards;
        }
        
        .small-box {
            animation: fadeInUp 0.5s ease forwards;
        }
    `;
    document.head.appendChild(style);

})();