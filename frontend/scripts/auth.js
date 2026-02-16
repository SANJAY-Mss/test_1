// Authentication utilities - Refactored with API Client

// Get token from storage
function getToken() {
    return localStorage.getItem(STORAGE_KEYS.ACCESS_TOKEN);
}

// Set token in storage
function setToken(token) {
    localStorage.setItem(STORAGE_KEYS.ACCESS_TOKEN, token);
}

// Get user from storage
function getUser() {
    const userStr = localStorage.getItem(STORAGE_KEYS.USER);
    return userStr ? JSON.parse(userStr) : null;
}

// Set user in storage
function setUser(user) {
    localStorage.setItem(STORAGE_KEYS.USER, JSON.stringify(user));
}

// Clear auth data
function clearAuth() {
    localStorage.removeItem(STORAGE_KEYS.ACCESS_TOKEN);
    localStorage.removeItem(STORAGE_KEYS.REFRESH_TOKEN);
    localStorage.removeItem(STORAGE_KEYS.USER);
}

// Check if user is authenticated
function isAuthenticated() {
    return !!getToken();
}

// Redirect to login if not authenticated
function requireAuth() {
    if (!isAuthenticated()) {
        window.location.href = '/pages/login.html';
        return false;
    }
    return true;
}

// Show error message using toast
function showError(elementId, message) {
    if (window.showToast) {
        showToast(message, 'error');
    }

    // Also show inline error if element exists
    const errorElement = document.getElementById(elementId);
    if (errorElement) {
        errorElement.textContent = message;
        errorElement.classList.add('show');
    }
}

// Clear error message
function clearError(elementId) {
    const errorElement = document.getElementById(elementId);
    if (errorElement) {
        errorElement.textContent = '';
        errorElement.classList.remove('show');
    }
}

// Clear all errors
function clearAllErrors() {
    document.querySelectorAll('.form-error').forEach(el => {
        el.textContent = '';
        el.classList.remove('show');
    });
    document.querySelectorAll('.form-input').forEach(el => {
        el.classList.remove('error');
    });
}

// Handle login using API client
async function handleLogin() {
    clearAllErrors();

    const email = document.getElementById('email').value.trim();
    const password = document.getElementById('password').value;

    // Validation
    if (!email) {
        showError('emailError', 'Email is required');
        document.getElementById('email').classList.add('error');
        return;
    }

    if (!password) {
        showError('passwordError', 'Password is required');
        document.getElementById('password').classList.add('error');
        return;
    }

    const submitBtn = document.getElementById('submitBtn');
    setButtonLoading(submitBtn, true);

    try {
        const data = await apiClient.post(API_ENDPOINTS.LOGIN, {
            email,
            password
        });

        // Store auth data
        setToken(data.access_token);
        if (data.refresh_token) {
            localStorage.setItem(STORAGE_KEYS.REFRESH_TOKEN, data.refresh_token);
        }
        setUser(data.user);

        showToast('Login successful!', 'success');

        // Redirect to dashboard
        setTimeout(() => {
            window.location.href = '/pages/dashboard.html';
        }, 500);

    } catch (error) {
        showError('formError', error.message || 'Login failed');
    } finally {
        setButtonLoading(submitBtn, false);
    }
}

// Handle registration using API client
async function handleRegister() {
    clearAllErrors();

    const fullName = document.getElementById('fullName').value.trim();
    const email = document.getElementById('email').value.trim();
    const password = document.getElementById('password').value;

    // Validation
    if (!fullName) {
        showError('fullNameError', 'Full name is required');
        document.getElementById('fullName').classList.add('error');
        return;
    }

    if (!email) {
        showError('emailError', 'Email is required');
        document.getElementById('email').classList.add('error');
        return;
    }

    if (!password) {
        showError('passwordError', 'Password is required');
        document.getElementById('password').classList.add('error');
        return;
    }

    if (password.length < 8) {
        showError('passwordError', 'Password must be at least 8 characters');
        document.getElementById('password').classList.add('error');
        return;
    }

    const submitBtn = document.getElementById('submitBtn');
    setButtonLoading(submitBtn, true);

    try {
        const data = await apiClient.post(API_ENDPOINTS.REGISTER, {
            full_name: fullName,
            email,
            password
        });

        // Store auth data
        setToken(data.access_token);
        if (data.refresh_token) {
            localStorage.setItem(STORAGE_KEYS.REFRESH_TOKEN, data.refresh_token);
        }
        setUser(data.user);

        showToast('Registration successful!', 'success');

        // Redirect to dashboard
        setTimeout(() => {
            window.location.href = '/pages/dashboard.html';
        }, 500);

    } catch (error) {
        showError('registerError', error.message || 'Registration failed');
    } finally {
        setButtonLoading(submitBtn, false);
    }
}

// Logout
function logout() {
    clearAuth();
    showToast('Logged out successfully', 'info');
    window.location.href = '/index.html';
}

// Refresh token using API client
async function refreshToken() {
    const refreshToken = localStorage.getItem(STORAGE_KEYS.REFRESH_TOKEN);

    if (!refreshToken) {
        logout();
        return null;
    }

    try {
        const data = await apiClient.post(API_ENDPOINTS.REFRESH, {
            refresh_token: refreshToken
        }, { skipAuth: true });

        setToken(data.access_token);
        return data.access_token;

    } catch (error) {
        logout();
        return null;
    }
}

// Setup form enter key handling
document.addEventListener('DOMContentLoaded', () => {
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                e.preventDefault();
                const submitBtn = form.querySelector('button[type="submit"]');
                if (submitBtn) {
                    submitBtn.click();
                }
            }
        });
    });
});
