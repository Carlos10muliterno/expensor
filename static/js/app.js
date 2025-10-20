/**
 * Expensor Personal Finance Tracker - JavaScript Application
 * 
 * This file contains all the client-side JavaScript functionality
 * for the personal finance tracking application.
 */

// Global application state
const AppState = {
    user: null,
    language: 'en',
    isLoading: false,
    notifications: []
};

// Utility functions
const Utils = {
    /**
     * Format a number as currency
     * @param {number} amount - The amount to format
     * @param {string} currency - The currency code (default: USD)
     * @returns {string} Formatted currency string
     */
    formatCurrency: function(amount, currency = 'USD') {
        if (typeof amount !== 'number' || isNaN(amount)) {
            amount = 0;
        }
        
        try {
            return new Intl.NumberFormat('en-US', {
                style: 'currency',
                currency: currency,
                minimumFractionDigits: 0,
                maximumFractionDigits: 2
            }).format(amount);
        } catch (error) {
            return `$${amount.toFixed(2)}`;
        }
    },

    /**
     * Format a number as percentage
     * @param {number} value - The value to format
     * @param {number} decimals - Number of decimal places (default: 1)
     * @returns {string} Formatted percentage string
     */
    formatPercentage: function(value, decimals = 1) {
        if (typeof value !== 'number' || isNaN(value)) {
            return '0%';
        }
        return `${value.toFixed(decimals)}%`;
    },

    /**
     * Debounce function to limit function calls
     * @param {Function} func - Function to debounce
     * @param {number} wait - Wait time in milliseconds
     * @returns {Function} Debounced function
     */
    debounce: function(func, wait) {
        let timeout;
        return function executedFunction(...args) {
            const later = () => {
                clearTimeout(timeout);
                func(...args);
            };
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
        };
    },

    /**
     * Throttle function to limit function calls
     * @param {Function} func - Function to throttle
     * @param {number} limit - Time limit in milliseconds
     * @returns {Function} Throttled function
     */
    throttle: function(func, limit) {
        let inThrottle;
        return function() {
            const args = arguments;
            const context = this;
            if (!inThrottle) {
                func.apply(context, args);
                inThrottle = true;
                setTimeout(() => inThrottle = false, limit);
            }
        };
    },

    /**
     * Generate a random ID
     * @param {number} length - Length of the ID (default: 8)
     * @returns {string} Random ID string
     */
    generateId: function(length = 8) {
        const chars = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789';
        let result = '';
        for (let i = 0; i < length; i++) {
            result += chars.charAt(Math.floor(Math.random() * chars.length));
        }
        return result;
    },

    /**
     * Validate email format
     * @param {string} email - Email to validate
     * @returns {boolean} True if valid email format
     */
    isValidEmail: function(email) {
        const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        return emailRegex.test(email);
    },

    /**
     * Validate password strength
     * @param {string} password - Password to validate
     * @returns {object} Validation result with score and message
     */
    validatePassword: function(password) {
        const result = {
            score: 0,
            message: '',
            isValid: false
        };

        if (password.length < 8) {
            result.message = 'Password must be at least 8 characters long';
            return result;
        }

        if (/[a-z]/.test(password)) result.score++;
        if (/[A-Z]/.test(password)) result.score++;
        if (/[0-9]/.test(password)) result.score++;
        if (/[^A-Za-z0-9]/.test(password)) result.score++;

        if (result.score < 3) {
            result.message = 'Password must contain uppercase, lowercase, and numbers';
            return result;
        }

        result.isValid = true;
        result.message = 'Password is strong';
        return result;
    }
};

// Notification system
const Notifications = {
    /**
     * Show a notification
     * @param {string} message - Notification message
     * @param {string} type - Notification type (success, error, warning, info)
     * @param {number} duration - Duration in milliseconds (default: 5000)
     */
    show: function(message, type = 'info', duration = 5000) {
        const notification = {
            id: Utils.generateId(),
            message: message,
            type: type,
            timestamp: Date.now()
        };

        AppState.notifications.push(notification);
        this.render(notification);

        // Auto-remove notification
        setTimeout(() => {
            this.remove(notification.id);
        }, duration);
    },

    /**
     * Render a notification element
     * @param {object} notification - Notification object
     */
    render: function(notification) {
        const container = this.getContainer();
        const element = document.createElement('div');
        element.id = `notification-${notification.id}`;
        element.className = `notification notification-${notification.type}`;
        element.innerHTML = `
            <div class="flex items-center justify-between">
                <span>${notification.message}</span>
                <button onclick="Notifications.remove('${notification.id}')" class="ml-4 text-white hover:text-gray-200">
                    <i data-lucide="x" class="w-4 h-4"></i>
                </button>
            </div>
        `;

        container.appendChild(element);
        
        // Re-initialize Lucide icons for the new element
        if (typeof lucide !== 'undefined') {
            lucide.createIcons();
        }
    },

    /**
     * Remove a notification
     * @param {string} id - Notification ID
     */
    remove: function(id) {
        const element = document.getElementById(`notification-${id}`);
        if (element) {
            element.style.animation = 'slideOutRight 0.3s ease-in';
            setTimeout(() => {
                element.remove();
            }, 300);
        }

        // Remove from state
        AppState.notifications = AppState.notifications.filter(n => n.id !== id);
    },

    /**
     * Get or create notification container
     * @returns {HTMLElement} Notification container
     */
    getContainer: function() {
        let container = document.getElementById('notification-container');
        if (!container) {
            container = document.createElement('div');
            container.id = 'notification-container';
            container.className = 'fixed top-4 right-4 z-50 space-y-2';
            document.body.appendChild(container);
        }
        return container;
    }
};

// Loading system
const Loading = {
    /**
     * Show loading state
     * @param {string} elementId - Element ID to show loading in
     * @param {string} message - Loading message (default: 'Loading...')
     */
    show: function(elementId, message = 'Loading...') {
        const element = document.getElementById(elementId);
        if (element) {
            element.dataset.originalContent = element.innerHTML;
            element.innerHTML = `
                <div class="flex items-center justify-center p-4">
                    <div class="loading mr-2"></div>
                    <span>${message}</span>
                </div>
            `;
        }
        AppState.isLoading = true;
    },

    /**
     * Hide loading state
     * @param {string} elementId - Element ID to hide loading in
     */
    hide: function(elementId) {
        const element = document.getElementById(elementId);
        if (element && element.dataset.originalContent) {
            element.innerHTML = element.dataset.originalContent;
            delete element.dataset.originalContent;
        }
        AppState.isLoading = false;
    },

    /**
     * Show global loading overlay
     * @param {string} message - Loading message
     */
    showOverlay: function(message = 'Loading...') {
        const overlay = document.createElement('div');
        overlay.id = 'loading-overlay';
        overlay.className = 'loading-overlay';
        overlay.innerHTML = `
            <div class="text-center">
                <div class="loading mb-4"></div>
                <p class="text-white">${message}</p>
            </div>
        `;
        document.body.appendChild(overlay);
    },

    /**
     * Hide global loading overlay
     */
    hideOverlay: function() {
        const overlay = document.getElementById('loading-overlay');
        if (overlay) {
            overlay.remove();
        }
    }
};

// Form validation
const FormValidation = {
    /**
     * Validate a form field
     * @param {HTMLElement} field - Form field element
     * @param {object} rules - Validation rules
     * @returns {object} Validation result
     */
    validateField: function(field, rules) {
        const value = field.value.trim();
        const result = {
            isValid: true,
            message: ''
        };

        // Required validation
        if (rules.required && !value) {
            result.isValid = false;
            result.message = rules.requiredMessage || 'This field is required';
            return result;
        }

        // Email validation
        if (rules.email && value && !Utils.isValidEmail(value)) {
            result.isValid = false;
            result.message = 'Please enter a valid email address';
            return result;
        }

        // Min length validation
        if (rules.minLength && value.length < rules.minLength) {
            result.isValid = false;
            result.message = `Must be at least ${rules.minLength} characters`;
            return result;
        }

        // Max length validation
        if (rules.maxLength && value.length > rules.maxLength) {
            result.isValid = false;
            result.message = `Must be no more than ${rules.maxLength} characters`;
            return result;
        }

        // Pattern validation
        if (rules.pattern && value && !rules.pattern.test(value)) {
            result.isValid = false;
            result.message = rules.patternMessage || 'Invalid format';
            return result;
        }

        // Custom validation
        if (rules.custom && typeof rules.custom === 'function') {
            const customResult = rules.custom(value);
            if (!customResult.isValid) {
                result.isValid = false;
                result.message = customResult.message;
                return result;
            }
        }

        return result;
    },

    /**
     * Validate entire form
     * @param {HTMLElement} form - Form element
     * @param {object} rules - Validation rules object
     * @returns {object} Validation result
     */
    validateForm: function(form, rules) {
        const result = {
            isValid: true,
            errors: {}
        };

        for (const [fieldName, fieldRules] of Object.entries(rules)) {
            const field = form.querySelector(`[name="${fieldName}"]`);
            if (field) {
                const fieldResult = this.validateField(field, fieldRules);
                if (!fieldResult.isValid) {
                    result.isValid = false;
                    result.errors[fieldName] = fieldResult.message;
                }
            }
        }

        return result;
    },

    /**
     * Show field error
     * @param {HTMLElement} field - Form field element
     * @param {string} message - Error message
     */
    showFieldError: function(field, message) {
        this.clearFieldError(field);
        
        field.classList.add('border-red-500');
        const errorElement = document.createElement('div');
        errorElement.className = 'field-error text-red-400 text-sm mt-1';
        errorElement.textContent = message;
        field.parentNode.appendChild(errorElement);
    },

    /**
     * Clear field error
     * @param {HTMLElement} field - Form field element
     */
    clearFieldError: function(field) {
        field.classList.remove('border-red-500');
        const errorElement = field.parentNode.querySelector('.field-error');
        if (errorElement) {
            errorElement.remove();
        }
    }
};

// API client
const API = {
    /**
     * Make an API request
     * @param {string} url - Request URL
     * @param {object} options - Request options
     * @returns {Promise} API response
     */
    request: async function(url, options = {}) {
        const defaultOptions = {
            headers: {
                'Content-Type': 'application/json',
            },
        };

        const config = { ...defaultOptions, ...options };

        try {
            const response = await fetch(url, config);
            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error || `HTTP error! status: ${response.status}`);
            }

            return data;
        } catch (error) {
            console.error('API request failed:', error);
            throw error;
        }
    },

    /**
     * GET request
     * @param {string} url - Request URL
     * @returns {Promise} API response
     */
    get: function(url) {
        return this.request(url, { method: 'GET' });
    },

    /**
     * POST request
     * @param {string} url - Request URL
     * @param {object} data - Request data
     * @returns {Promise} API response
     */
    post: function(url, data) {
        return this.request(url, {
            method: 'POST',
            body: JSON.stringify(data),
        });
    },

    /**
     * PUT request
     * @param {string} url - Request URL
     * @param {object} data - Request data
     * @returns {Promise} API response
     */
    put: function(url, data) {
        return this.request(url, {
            method: 'PUT',
            body: JSON.stringify(data),
        });
    },

    /**
     * DELETE request
     * @param {string} url - Request URL
     * @returns {Promise} API response
     */
    delete: function(url) {
        return this.request(url, { method: 'DELETE' });
    }
};

// Chart utilities
const Charts = {
    /**
     * Create a pie chart
     * @param {string} canvasId - Canvas element ID
     * @param {object} data - Chart data
     * @param {object} options - Chart options
     * @returns {Chart} Chart.js instance
     */
    createPieChart: function(canvasId, data, options = {}) {
        const ctx = document.getElementById(canvasId);
        if (!ctx) {
            console.error(`Canvas element with ID '${canvasId}' not found`);
            return null;
        }

        const defaultOptions = {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        color: '#d1d5db',
                        usePointStyle: true,
                        padding: 20
                    }
                }
            }
        };

        return new Chart(ctx, {
            type: 'pie',
            data: data,
            options: { ...defaultOptions, ...options }
        });
    },

    /**
     * Create a doughnut chart
     * @param {string} canvasId - Canvas element ID
     * @param {object} data - Chart data
     * @param {object} options - Chart options
     * @returns {Chart} Chart.js instance
     */
    createDoughnutChart: function(canvasId, data, options = {}) {
        const ctx = document.getElementById(canvasId);
        if (!ctx) {
            console.error(`Canvas element with ID '${canvasId}' not found`);
            return null;
        }

        const defaultOptions = {
            responsive: true,
            maintainAspectRatio: false,
            cutout: '60%',
            plugins: {
                legend: {
                    display: false
                }
            }
        };

        return new Chart(ctx, {
            type: 'doughnut',
            data: data,
            options: { ...defaultOptions, ...options }
        });
    },

    /**
     * Create a bar chart
     * @param {string} canvasId - Canvas element ID
     * @param {object} data - Chart data
     * @param {object} options - Chart options
     * @returns {Chart} Chart.js instance
     */
    createBarChart: function(canvasId, data, options = {}) {
        const ctx = document.getElementById(canvasId);
        if (!ctx) {
            console.error(`Canvas element with ID '${canvasId}' not found`);
            return null;
        }

        const defaultOptions = {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    labels: {
                        color: '#d1d5db'
                    }
                }
            },
            scales: {
                x: {
                    ticks: {
                        color: '#9ca3af'
                    },
                    grid: {
                        color: '#374151'
                    }
                },
                y: {
                    ticks: {
                        color: '#9ca3af'
                    },
                    grid: {
                        color: '#374151'
                    }
                }
            }
        };

        return new Chart(ctx, {
            type: 'bar',
            data: data,
            options: { ...defaultOptions, ...options }
        });
    }
};

// Local storage utilities
const Storage = {
    /**
     * Set item in local storage
     * @param {string} key - Storage key
     * @param {any} value - Value to store
     */
    set: function(key, value) {
        try {
            localStorage.setItem(key, JSON.stringify(value));
        } catch (error) {
            console.error('Failed to save to localStorage:', error);
        }
    },

    /**
     * Get item from local storage
     * @param {string} key - Storage key
     * @param {any} defaultValue - Default value if key doesn't exist
     * @returns {any} Stored value or default
     */
    get: function(key, defaultValue = null) {
        try {
            const item = localStorage.getItem(key);
            return item ? JSON.parse(item) : defaultValue;
        } catch (error) {
            console.error('Failed to read from localStorage:', error);
            return defaultValue;
        }
    },

    /**
     * Remove item from local storage
     * @param {string} key - Storage key
     */
    remove: function(key) {
        try {
            localStorage.removeItem(key);
        } catch (error) {
            console.error('Failed to remove from localStorage:', error);
        }
    },

    /**
     * Clear all local storage
     */
    clear: function() {
        try {
            localStorage.clear();
        } catch (error) {
            console.error('Failed to clear localStorage:', error);
        }
    }
};

// Application initialization
document.addEventListener('DOMContentLoaded', function() {
    // Initialize Lucide icons
    if (typeof lucide !== 'undefined') {
        lucide.createIcons();
    }

    // Initialize tooltips
    const tooltips = document.querySelectorAll('[data-tooltip]');
    tooltips.forEach(element => {
        element.classList.add('tooltip');
    });

    // Initialize form validation
    const forms = document.querySelectorAll('form[data-validate]');
    forms.forEach(form => {
        form.addEventListener('submit', function(e) {
            const rules = JSON.parse(form.dataset.validate || '{}');
            const validation = FormValidation.validateForm(form, rules);
            
            if (!validation.isValid) {
                e.preventDefault();
                
                // Clear previous errors
                form.querySelectorAll('.field-error').forEach(error => error.remove());
                form.querySelectorAll('.border-red-500').forEach(field => field.classList.remove('border-red-500'));
                
                // Show new errors
                Object.entries(validation.errors).forEach(([fieldName, message]) => {
                    const field = form.querySelector(`[name="${fieldName}"]`);
                    if (field) {
                        FormValidation.showFieldError(field, message);
                    }
                });
            }
        });
    });

    // Initialize auto-save for forms
    const autoSaveForms = document.querySelectorAll('form[data-autosave]');
    autoSaveForms.forEach(form => {
        const inputs = form.querySelectorAll('input, textarea, select');
        const saveKey = form.dataset.autosave;
        
        // Load saved data
        const savedData = Storage.get(saveKey, {});
        Object.entries(savedData).forEach(([name, value]) => {
            const field = form.querySelector(`[name="${name}"]`);
            if (field) {
                field.value = value;
            }
        });
        
        // Save on input change
        const saveData = Utils.debounce(() => {
            const formData = new FormData(form);
            const data = {};
            for (const [key, value] of formData.entries()) {
                data[key] = value;
            }
            Storage.set(saveKey, data);
        }, 1000);
        
        inputs.forEach(input => {
            input.addEventListener('input', saveData);
        });
    });

    // Initialize responsive navigation
    const mobileNavToggle = document.getElementById('mobile-nav-toggle');
    const mobileNav = document.getElementById('mobile-nav');
    
    if (mobileNavToggle && mobileNav) {
        mobileNavToggle.addEventListener('click', function() {
            mobileNav.classList.toggle('hidden');
        });
    }

    // Initialize theme toggle
    const themeToggle = document.getElementById('theme-toggle');
    if (themeToggle) {
        themeToggle.addEventListener('click', function() {
            document.documentElement.classList.toggle('dark');
            const isDark = document.documentElement.classList.contains('dark');
            Storage.set('theme', isDark ? 'dark' : 'light');
        });
        
        // Load saved theme
        const savedTheme = Storage.get('theme', 'dark');
        if (savedTheme === 'dark') {
            document.documentElement.classList.add('dark');
        }
    }

    console.log('Expensor application initialized');
});

// Export utilities for global access
window.Utils = Utils;
window.Notifications = Notifications;
window.Loading = Loading;
window.FormValidation = FormValidation;
window.API = API;
window.Charts = Charts;
window.Storage = Storage;
window.AppState = AppState;
