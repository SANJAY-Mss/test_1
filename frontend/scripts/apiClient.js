/**
 * Centralized API Client
 * Handles all HTTP requests with automatic auth, error handling, and retries
 */

class APIClient {
    constructor() {
        this.baseURL = API_BASE_URL || 'http://localhost:5000';
        this.timeout = 30000; // 30 seconds
        this.maxRetries = 2;
    }

    /**
     * Get auth token from storage
     */
    getAuthToken() {
        return localStorage.getItem(STORAGE_KEYS.ACCESS_TOKEN);
    }

    /**
     * Build headers with automatic auth injection
     */
    buildHeaders(customHeaders = {}) {
        const headers = {
            'Content-Type': 'application/json',
            ...customHeaders
        };

        const token = this.getAuthToken();
        if (token) {
            headers['Authorization'] = `Bearer ${token}`;
        }

        return headers;
    }

    /**
     * Handle 401 Unauthorized - redirect to login
     */
    handle401() {
        // Clear auth data
        localStorage.removeItem(STORAGE_KEYS.ACCESS_TOKEN);
        localStorage.removeItem(STORAGE_KEYS.REFRESH_TOKEN);
        localStorage.removeItem(STORAGE_KEYS.USER);

        // Show toast if available
        if (window.showToast) {
            window.showToast('Session expired. Please login again.', 'error');
        }

        // Redirect to login
        if (!window.location.pathname.includes('index.html')) {
            window.location.href = '/index.html';
        }
    }

    /**
     * Normalize error response
     */
    normalizeError(error, response) {
        if (response) {
            return {
                message: response.message || response.error || 'Request failed',
                status: response.status || 500,
                code: response.error_code || 'UNKNOWN_ERROR'
            };
        }

        if (error.name === 'AbortError') {
            return {
                message: 'Request timeout',
                status: 408,
                code: 'TIMEOUT'
            };
        }

        return {
            message: error.message || 'Network error',
            status: 0,
            code: 'NETWORK_ERROR'
        };
    }

    /**
     * Make HTTP request with timeout and retry logic
     */
    async request(endpoint, options = {}, retryCount = 0) {
        const {
            method = 'GET',
            body = null,
            headers = {},
            skipAuth = false,
            timeout = this.timeout
        } = options;

        const url = endpoint.startsWith('http') ? endpoint : `${this.baseURL}${endpoint}`;

        // Build request options
        const requestOptions = {
            method,
            headers: skipAuth ? headers : this.buildHeaders(headers)
        };

        if (body) {
            if (body instanceof FormData) {
                // Remove Content-Type for FormData (browser sets it with boundary)
                delete requestOptions.headers['Content-Type'];
                requestOptions.body = body;
            } else {
                requestOptions.body = JSON.stringify(body);
            }
        }

        // Add credentials for cookie support
        requestOptions.credentials = 'include';

        // Create abort controller for timeout
        const controller = new AbortController();
        const timeoutId = setTimeout(() => controller.abort(), timeout);
        requestOptions.signal = controller.signal;

        try {
            const response = await fetch(url, requestOptions);
            clearTimeout(timeoutId);

            // Handle 401 Unauthorized
            if (response.status === 401) {
                this.handle401();
                throw new Error('Unauthorized');
            }

            // Parse response
            const contentType = response.headers.get('content-type');
            let data;

            if (contentType && contentType.includes('application/json')) {
                data = await response.json();
            } else {
                data = await response.text();
            }

            // Handle non-2xx responses
            if (!response.ok) {
                const error = this.normalizeError(null, data);
                throw Object.assign(new Error(error.message), error);
            }

            return data;

        } catch (error) {
            clearTimeout(timeoutId);

            // Retry logic for GET requests
            if (method === 'GET' && retryCount < this.maxRetries && error.code !== 'TIMEOUT') {
                console.log(`Retrying request (${retryCount + 1}/${this.maxRetries})...`);
                await new Promise(resolve => setTimeout(resolve, 1000 * (retryCount + 1)));
                return this.request(endpoint, options, retryCount + 1);
            }

            throw error;
        }
    }

    /**
     * Convenience methods
     */
    async get(endpoint, options = {}) {
        return this.request(endpoint, { ...options, method: 'GET' });
    }

    async post(endpoint, body, options = {}) {
        return this.request(endpoint, { ...options, method: 'POST', body });
    }

    async put(endpoint, body, options = {}) {
        return this.request(endpoint, { ...options, method: 'PUT', body });
    }

    async delete(endpoint, options = {}) {
        return this.request(endpoint, { ...options, method: 'DELETE' });
    }

    async patch(endpoint, body, options = {}) {
        return this.request(endpoint, { ...options, method: 'PATCH', body });
    }
}

// Create global instance
const apiClient = new APIClient();

// Export for use in other modules
if (typeof module !== 'undefined' && module.exports) {
    module.exports = { APIClient, apiClient };
}
