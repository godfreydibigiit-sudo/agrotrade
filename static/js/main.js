/**
 * AgroTrade - Main JavaScript
 * Handles notifications, UI interactions, and AJAX calls
 */

(function() {
    'use strict';

    // =========================================================================
    // NOTIFICATION SYSTEM
    // =========================================================================
    
    const NotificationSystem = {
        pollInterval: 30000, // 30 seconds
        pollTimer: null,
        
        init: function() {
            this.startPolling();
            this.bindEvents();
        },
        
        startPolling: function() {
            this.fetchUnreadCount();
            this.pollTimer = setInterval(() => {
                this.fetchUnreadCount();
            }, this.pollInterval);
        },
        
        stopPolling: function() {
            if (this.pollTimer) {
                clearInterval(this.pollTimer);
                this.pollTimer = null;
            }
        },
        
        fetchUnreadCount: function() {
            fetch('/notifications/api/unread-count/')
                .then(response => {
                    if (!response.ok) throw new Error('Network error');
                    return response.json();
                })
                .then(data => {
                    this.updateBadge(data.unread_count);
                    this.updateDropdown(data.recent_notifications);
                })
                .catch(error => {
                    console.error('Notification fetch error:', error);
                });
        },
        
        updateBadge: function(count) {
            const badge = document.getElementById('notification-badge');
            const mobileBadge = document.getElementById('notification-badge-mobile');
            
            if (badge) {
                badge.textContent = count;
                badge.style.display = count > 0 ? 'inline-block' : 'none';
            }
            
            if (mobileBadge) {
                mobileBadge.textContent = count;
                mobileBadge.style.display = count > 0 ? 'inline-block' : 'none';
            }
        },
        
        updateDropdown: function(notifications) {
            const container = document.getElementById('notification-dropdown-list');
            if (!container) return;
            
            if (notifications.length === 0) {
                container.innerHTML = `
                    <div class="text-center py-4">
                        <i class="fas fa-bell-slash fa-2x text-muted mb-2"></i>
                        <p class="text-muted mb-0">No new notifications</p>
                    </div>
                `;
                return;
            }
            
            let html = '';
            notifications.forEach(notification => {
                html += `
                    <a href="${notification.url}" class="notification-item d-flex align-items-start gap-3 text-decoration-none ${notification.is_read ? '' : 'unread'}">
                        <div class="notification-icon">
                            <i class="${notification.icon}"></i>
                        </div>
                        <div class="notification-content">
                            <div class="notification-title">${notification.title}</div>
                            <div class="notification-message">${notification.message}</div>
                            <div class="notification-time mt-1">${notification.time_ago}</div>
                        </div>
                    </a>
                `;
            });
            
            container.innerHTML = html;
        },
        
        bindEvents: function() {
            // Mark all as read
            const markAllBtn = document.getElementById('mark-all-read');
            if (markAllBtn) {
                markAllBtn.addEventListener('click', (e) => {
                    e.preventDefault();
                    this.markAllAsRead();
                });
            }
        },
        
        markAllAsRead: function() {
            fetch('/notifications/mark-all-read/', {
                method: 'POST',
                headers: {
                    'X-CSRFToken': this.getCSRFToken(),
                    'X-Requested-With': 'XMLHttpRequest',
                },
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    this.fetchUnreadCount();
                }
            })
            .catch(error => {
                console.error('Error marking notifications as read:', error);
            });
        },
        
        getCSRFToken: function() {
            const cookie = document.cookie.split(';').find(c => c.trim().startsWith('csrftoken='));
            if (cookie) {
                return cookie.split('=')[1];
            }
            const metaTag = document.querySelector('meta[name="csrf-token"]');
            return metaTag ? metaTag.getAttribute('content') : '';
        }
    };

    // =========================================================================
    // TOAST NOTIFICATIONS
    // =========================================================================
    
    const ToastSystem = {
        init: function() {
            this.showDjangoMessages();
        },
        
        showDjangoMessages: function() {
            const messagesContainer = document.getElementById('django-messages');
            if (!messagesContainer) return;
            
            const alerts = messagesContainer.querySelectorAll('.alert');
            alerts.forEach(alert => {
                const toast = this.createToast(
                    alert.className.includes('success') ? 'success' :
                    alert.className.includes('danger') ? 'danger' :
                    alert.className.includes('warning') ? 'warning' : 'info',
                    alert.textContent.trim()
                );
                this.show(toast);
                alert.remove();
            });
        },
        
        createToast: function(type, message) {
            const icons = {
                success: 'fa-check-circle',
                danger: 'fa-exclamation-circle',
                warning: 'fa-exclamation-triangle',
                info: 'fa-info-circle',
            };
            
            const colors = {
                success: 'var(--color-success)',
                danger: 'var(--color-danger)',
                warning: 'var(--color-warning)',
                info: 'var(--color-info)',
            };
            
            const toastEl = document.createElement('div');
            toastEl.className = 'toast align-items-center border-0';
            toastEl.setAttribute('role', 'alert');
            toastEl.setAttribute('aria-live', 'assertive');
            toastEl.setAttribute('aria-atomic', 'true');
            toastEl.style.cssText = `
                position: fixed;
                top: 20px;
                right: 20px;
                z-index: 9999;
                min-width: 300px;
                background: white;
                border-left: 4px solid ${colors[type]};
                box-shadow: 0 10px 30px rgba(0,0,0,0.1);
                border-radius: 8px;
                opacity: 0;
                transform: translateX(100%);
                transition: all 0.3s ease;
            `;
            
            toastEl.innerHTML = `
                <div class="d-flex">
                    <div class="toast-body d-flex align-items-center gap-3">
                        <i class="fas ${icons[type]} fa-lg" style="color: ${colors[type]};"></i>
                        <div>${message}</div>
                    </div>
                    <button type="button" class="btn-close me-2 m-auto" data-bs-dismiss="toast" aria-label="Close"></button>
                </div>
            `;
            
            return toastEl;
        },
        
        show: function(toastEl) {
            document.body.appendChild(toastEl);
            
            // Animate in
            setTimeout(() => {
                toastEl.style.opacity = '1';
                toastEl.style.transform = 'translateX(0)';
            }, 10);
            
            // Auto dismiss after 5 seconds
            setTimeout(() => {
                toastEl.style.opacity = '0';
                toastEl.style.transform = 'translateX(100%)';
                setTimeout(() => toastEl.remove(), 300);
            }, 5000);
            
            // Click to dismiss
            const closeBtn = toastEl.querySelector('.btn-close');
            if (closeBtn) {
                closeBtn.addEventListener('click', () => {
                    toastEl.style.opacity = '0';
                    toastEl.style.transform = 'translateX(100%)';
                    setTimeout(() => toastEl.remove(), 300);
                });
            }
        }
    };

    // =========================================================================
    // CONFIRMATION DIALOGS
    // =========================================================================
    
    const ConfirmDialog = {
        init: function() {
            this.bindDeleteButtons();
            this.bindCancelButtons();
        },
        
        bindDeleteButtons: function() {
            document.querySelectorAll('[data-confirm]').forEach(button => {
                button.addEventListener('click', (e) => {
                    const message = button.getAttribute('data-confirm') || 'Are you sure?';
                    if (!confirm(message)) {
                        e.preventDefault();
                        e.stopPropagation();
                    }
                });
            });
        },
        
        bindCancelButtons: function() {
            document.querySelectorAll('[data-confirm-cancel]').forEach(button => {
                button.addEventListener('click', (e) => {
                    const message = button.getAttribute('data-confirm-cancel') || 
                                  'Are you sure you want to cancel this order?';
                    const reason = prompt(message + '\n\nPlease provide a reason:');
                    
                    if (reason === null) {
                        e.preventDefault();
                        return;
                    }
                    
                    // Add reason to form
                    const form = button.closest('form');
                    if (form) {
                        let reasonInput = form.querySelector('input[name="reason"]');
                        if (!reasonInput) {
                            reasonInput = document.createElement('input');
                            reasonInput.type = 'hidden';
                            reasonInput.name = 'reason';
                            form.appendChild(reasonInput);
                        }
                        reasonInput.value = reason;
                    }
                });
            });
        }
    };

    // =========================================================================
    // SEARCH & FILTER
    // =========================================================================
    
    const SearchFilter = {
        init: function() {
            this.bindFilterAutoSubmit();
            this.bindClearFilters();
        },
        
        bindFilterAutoSubmit: function() {
            document.querySelectorAll('.filter-auto-submit').forEach(select => {
                select.addEventListener('change', () => {
                    select.closest('form').submit();
                });
            });
        },
        
        bindClearFilters: function() {
            document.querySelectorAll('.clear-filters').forEach(button => {
                button.addEventListener('click', (e) => {
                    e.preventDefault();
                    const form = button.closest('form');
                    if (form) {
                        form.querySelectorAll('input, select').forEach(input => {
                            if (input.type === 'hidden') return;
                            input.value = '';
                        });
                        form.submit();
                    }
                });
            });
        }
    };

    // =========================================================================
    // MOBILE SIDEBAR TOGGLE
    // =========================================================================
    
    const MobileSidebar = {
        init: function() {
            const toggle = document.getElementById('sidebar-toggle');
            const sidebar = document.getElementById('mobile-sidebar');
            const overlay = document.getElementById('sidebar-overlay');
            
            if (toggle && sidebar) {
                toggle.addEventListener('click', () => {
                    sidebar.classList.toggle('show');
                    overlay.classList.toggle('show');
                    document.body.classList.toggle('sidebar-open');
                });
                
                if (overlay) {
                    overlay.addEventListener('click', () => {
                        sidebar.classList.remove('show');
                        overlay.classList.remove('show');
                        document.body.classList.remove('sidebar-open');
                    });
                }
            }
        }
    };

    // =========================================================================
    // INITIALIZATION
    // =========================================================================
    
    document.addEventListener('DOMContentLoaded', () => {
        NotificationSystem.init();
        ToastSystem.init();
        ConfirmDialog.init();
        SearchFilter.init();
        MobileSidebar.init();
        
        // Initialize Bootstrap tooltips
        const tooltips = document.querySelectorAll('[data-bs-toggle="tooltip"]');
        tooltips.forEach(tooltip => new bootstrap.Tooltip(tooltip));
        
        // Initialize Bootstrap popovers
        const popovers = document.querySelectorAll('[data-bs-toggle="popover"]');
        popovers.forEach(popover => new bootstrap.Popover(popover));
    });

})();