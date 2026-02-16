// API Configuration
const API_BASE_URL = 'http://localhost:5000';

const API_ENDPOINTS = {
    // Auth
    REGISTER: `${API_BASE_URL}/api/auth/register`,
    LOGIN: `${API_BASE_URL}/api/auth/login`,
    ME: `${API_BASE_URL}/api/auth/me`,

    // Reports
    UPLOAD: `${API_BASE_URL}/api/reports/upload`,
    HISTORY: `${API_BASE_URL}/api/reports/history`,
    REPORT: (id) => `${API_BASE_URL}/api/reports/${id}`,
    REPORT_STATUS: (id) => `${API_BASE_URL}/api/reports/${id}/status`,
    DELETE_REPORT: (id) => `${API_BASE_URL}/api/reports/${id}`,
    DOWNLOAD_SUMMARY: (id) => `${API_BASE_URL}/api/reports/${id}/download-summary`,

    // Chat
    SEND_MESSAGE: `${API_BASE_URL}/api/chat/message`,
    CHAT_HISTORY: `${API_BASE_URL}/api/chat/history`,
    CLEAR_CHAT: `${API_BASE_URL}/api/chat/clear`
};

// Storage keys
const STORAGE_KEYS = {
    ACCESS_TOKEN: 'reportguard_access_token',
    REFRESH_TOKEN: 'reportguard_refresh_token',
    USER: 'reportguard_user'
};
