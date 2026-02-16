// Dashboard JavaScript - Refactored with API Client

// Check authentication
if (!requireAuth()) {
    throw new Error('Not authenticated');
}

let currentReportId = null;
let currentFilter = 'all';
let pollingInterval = null;

// Initialize dashboard
document.addEventListener('DOMContentLoaded', () => {
    loadUserInfo();
    setupNavigation();
    setupFileUpload();
    setupChat();
    setupFilters();
    setupSidebarToggle();

    // Clear any existing polling on page load
    clearPolling();
});

// Clear polling interval safely
function clearPolling() {
    if (pollingInterval) {
        clearInterval(pollingInterval);
        pollingInterval = null;
    }
}

// Clear polling on page navigation
window.addEventListener('beforeunload', clearPolling);

// Load user info
async function loadUserInfo() {
    const user = getUser();
    if (user) {
        const userName = document.getElementById('userName');
        const userEmail = document.getElementById('userEmail');
        const userAvatar = document.getElementById('userAvatar');

        userName.textContent = user.full_name;
        userEmail.textContent = user.email;
        userAvatar.textContent = user.full_name.charAt(0).toUpperCase();
    }
}

// Sidebar Toggle
function setupSidebarToggle() {
    const sidebar = document.querySelector('.sidebar');
    const toggleBtn = document.getElementById('sidebarToggle');
    const overlay = document.getElementById('sidebarOverlay');

    // Load saved state
    const isCollapsed = localStorage.getItem('sidebarCollapsed') === 'true';
    if (isCollapsed) {
        sidebar.classList.add('collapsed');
    }

    // Toggle handler
    const toggle = () => {
        sidebar.classList.toggle('collapsed');
        const collapsed = sidebar.classList.contains('collapsed');
        localStorage.setItem('sidebarCollapsed', collapsed);
    };

    if (toggleBtn) {
        toggleBtn.addEventListener('click', toggle);
    }

    if (overlay) {
        overlay.addEventListener('click', toggle);
    }

    // Auto-collapse on mobile
    const handleResize = () => {
        if (window.innerWidth < 768) {
            sidebar.classList.add('mobile');
        } else {
            sidebar.classList.remove('mobile');
        }
    };

    handleResize();
    window.addEventListener('resize', handleResize);
}

// Navigation
function setupNavigation() {
    document.querySelectorAll('.nav-item').forEach(item => {
        item.addEventListener('click', (e) => {
            e.preventDefault();
            const view = item.dataset.view;
            switchView(view);

            // Update active state
            document.querySelectorAll('.nav-item').forEach(i => i.classList.remove('active'));
            item.classList.add('active');
        });
    });
}

function switchView(viewName) {
    // Clear polling when switching views
    clearPolling();

    document.querySelectorAll('.view').forEach(v => v.classList.remove('active'));
    document.getElementById(`${viewName}View`).classList.add('active');

    if (viewName === 'history') {
        loadHistory();
    }
}

// File Upload
function setupFileUpload() {
    const uploadZone = document.getElementById('uploadZone');
    const fileInput = document.getElementById('fileInput');

    uploadZone.addEventListener('click', () => fileInput.click());

    uploadZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadZone.classList.add('drag-over');
    });

    uploadZone.addEventListener('dragleave', () => {
        uploadZone.classList.remove('drag-over');
    });

    uploadZone.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadZone.classList.remove('drag-over');

        const file = e.dataTransfer.files[0];
        if (file) {
            handleFileUpload(file);
        }
    });

    fileInput.addEventListener('change', (e) => {
        const file = e.target.files[0];
        if (file) {
            handleFileUpload(file);
        }
    });
}

async function handleFileUpload(file) {
    // Validate file type
    const allowedTypes = ['application/pdf', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'];
    if (!allowedTypes.includes(file.type)) {
        showToast('Please upload a PDF or DOCX file', 'error');
        return;
    }

    // Validate file size (10MB)
    const maxSize = 10 * 1024 * 1024;
    if (file.size > maxSize) {
        showToast('File size must be less than 10MB', 'error');
        return;
    }

    // Show progress UI
    document.getElementById('uploadZone').style.display = 'none';
    const progressDiv = document.getElementById('uploadProgress');
    progressDiv.style.display = 'block';

    document.getElementById('fileName').textContent = file.name;
    document.getElementById('fileSize').textContent = formatFileSize(file.size);
    updateProgress(10, 'Uploading file...');

    // Upload file using API client
    const formData = new FormData();
    formData.append('file', file);

    try {
        const data = await apiClient.post(API_ENDPOINTS.UPLOAD, formData);

        // File uploaded successfully
        currentReportId = data.data.report_id;

        showToast('File uploaded successfully', 'success');
        updateProgress(20, 'Processing report...');

        // Start polling for report status
        startReportPolling(currentReportId);

    } catch (error) {
        showToast(error.message || 'Upload failed', 'error');
        resetUpload();
    }
}

// Enhanced polling with progress and status badges
function startReportPolling(reportId) {
    // Clear any existing polling
    clearPolling();

    // Poll every 2 seconds
    pollingInterval = setInterval(async () => {
        try {
            const data = await apiClient.get(API_ENDPOINTS.REPORT_STATUS(reportId));

            const status = data.data.status;
            const progress = data.data.progress || 0;
            const errorMessage = data.data.error_message;

            // Update progress bar and status
            updateProgress(progress, getStatusText(status, progress));
            updateStatusBadge(status);

            // Check if processing is complete
            if (status === 'completed') {
                clearPolling();
                showToast('Analysis completed successfully!', 'success');
                loadCompletedReport(reportId);
            } else if (status === 'failed') {
                clearPolling();
                showToast('Analysis failed', 'error');
                showProcessingError(errorMessage || 'Processing failed', reportId);
            }

        } catch (error) {
            console.error('Polling error:', error);
            // Don't stop polling on network errors
        }
    }, 2000);
}

// Update progress bar with percentage
function updateProgress(percentage, statusText) {
    const progressFill = document.getElementById('progressFill');
    const progressStatus = document.getElementById('progressStatus');
    const progressPercentage = document.getElementById('progressPercentage');

    if (progressFill) {
        progressFill.style.width = `${percentage}%`;
    }

    if (progressStatus) {
        progressStatus.textContent = statusText;
    }

    if (progressPercentage) {
        progressPercentage.textContent = `${Math.round(percentage)}%`;
    }
}

// Get status text based on status and progress
function getStatusText(status, progress) {
    switch (status) {
        case 'pending':
            return 'Queued for processing...';
        case 'processing':
            return `Analyzing report... ${Math.round(progress)}%`;
        case 'completed':
            return 'Analysis complete!';
        case 'failed':
            return 'Analysis failed';
        default:
            return 'Processing...';
    }
}

// Update status badge
function updateStatusBadge(status) {
    const badge = document.getElementById('statusBadge');
    if (!badge) return;

    badge.className = `status-badge ${status}`;
    badge.textContent = status;
}

// Show processing error with retry button
function showProcessingError(errorMessage, reportId) {
    const progressDiv = document.getElementById('uploadProgress');
    progressDiv.innerHTML = `
        <div class="empty-state">
            <div class="empty-state-icon" style="color: #ef4444;">
                <svg width="64" height="64" viewBox="0 0 64 64" fill="none">
                    <circle cx="32" cy="32" r="24" stroke="currentColor" stroke-width="3"/>
                    <path d="M32 20V36M32 44V44.5" stroke="currentColor" stroke-width="3" stroke-linecap="round"/>
                </svg>
            </div>
            <h3 class="empty-state-title">Analysis Failed</h3>
            <p class="empty-state-description">${errorMessage}</p>
            <button class="empty-state-action" onclick="retryAnalysis(${reportId})" aria-label="Retry analysis">
                <svg width="18" height="18" viewBox="0 0 20 20" fill="none">
                    <path d="M4 12a8 8 0 1114.32-4M18 4v4h-4" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                </svg>
                Try Again
            </button>
            <button class="btn btn-secondary" onclick="resetUpload()" style="margin-top: 12px;">
                Upload New File
            </button>
        </div>
    `;
}

// Retry failed analysis
async function retryAnalysis(reportId) {
    const btn = event.target.closest('button');
    setButtonLoading(btn, true);

    try {
        const data = await apiClient.post(`/api/reports/${reportId}/retry`);

        showToast('Restarting analysis...', 'info');

        // Reset UI and start polling
        document.getElementById('uploadProgress').innerHTML = `
            <div class="progress-bar-container">
                <span class="progress-percentage" id="progressPercentage">0%</span>
                <div class="progress-bar">
                    <div class="progress-fill" id="progressFill"></div>
                </div>
            </div>
            <div class="status-badge-container">
                <span class="status-badge pending" id="statusBadge">pending</span>
            </div>
            <p class="progress-text" id="progressStatus">Restarting analysis...</p>
        `;

        startReportPolling(reportId);

    } catch (error) {
        showToast(error.message || 'Failed to retry analysis', 'error');
    } finally {
        setButtonLoading(btn, false);
    }
}

// Load completed report
async function loadCompletedReport(reportId) {
    try {
        const data = await apiClient.get(API_ENDPOINTS.REPORT_DETAIL(reportId));
        const report = data.data;

        // Hide upload progress
        document.getElementById('uploadProgress').style.display = 'none';

        // Show results section
        const resultsSection = document.getElementById('resultsSection');
        resultsSection.style.display = 'block';

        // Update scores
        updateScore('compliance', report.compliance_score);
        updateScore('grammar', report.grammar_score);
        updateScore('formatting', report.formatting_score);

        // Load errors
        loadErrors(report.id);

    } catch (error) {
        showToast('Failed to load report details', 'error');
    }
}

// Update score display
function updateScore(type, score) {
    const scoreValue = document.getElementById(`${type}Score`);
    const scoreFill = document.getElementById(`${type}Fill`);

    if (scoreValue) {
        scoreValue.textContent = `${score}%`;
    }

    if (scoreFill) {
        scoreFill.style.width = `${score}%`;

        // Color based on score
        if (score >= 80) {
            scoreFill.style.background = '#10b981';
        } else if (score >= 60) {
            scoreFill.style.background = '#f59e0b';
        } else {
            scoreFill.style.background = '#ef4444';
        }
    }
}

// Load errors with lazy loading
async function loadErrors(reportId, severity = 'all') {
    const errorsList = document.getElementById('errorsList');

    showSkeleton(errorsList, 'list');

    try {
        const endpoint = severity === 'all'
            ? API_ENDPOINTS.REPORT_ERRORS(reportId)
            : `${API_ENDPOINTS.REPORT_ERRORS(reportId)}?severity=${severity}`;

        const data = await apiClient.get(endpoint);
        const errors = data.data.errors;

        hideSkeleton(errorsList);

        if (errors.length === 0) {
            errorsList.innerHTML = EmptyStates.noErrors();
            return;
        }

        errorsList.innerHTML = errors.map(error => `
            <div class="error-item severity-${error.severity}" role="article" aria-label="${error.severity} severity error">
                <div class="error-header">
                    <span class="error-severity ${error.severity}">${error.severity}</span>
                    <span class="error-location">Page ${error.page_number || 'N/A'}</span>
                </div>
                <p class="error-description">${error.description}</p>
                ${error.suggestion ? `<p class="error-suggestion"><strong>Suggestion:</strong> ${error.suggestion}</p>` : ''}
            </div>
        `).join('');

    } catch (error) {
        hideSkeleton(errorsList);
        showToast('Failed to load errors', 'error');
        errorsList.innerHTML = '<p class="error-message">Failed to load errors. Please try again.</p>';
    }
}

// Setup filters
function setupFilters() {
    document.querySelectorAll('.filter-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            const severity = btn.dataset.severity;
            currentFilter = severity;

            // Update active state
            document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');

            // Reload errors with filter
            if (currentReportId) {
                loadErrors(currentReportId, severity);
            }
        });
    });
}

// Load history with skeleton loader
async function loadHistory() {
    const historyList = document.getElementById('historyList');

    showSkeleton(historyList, 'list');

    try {
        const data = await apiClient.get(API_ENDPOINTS.HISTORY);
        const reports = data.data.reports;

        hideSkeleton(historyList);

        if (reports.length === 0) {
            historyList.innerHTML = EmptyStates.noReports();
            return;
        }

        historyList.innerHTML = reports.map(report => `
            <div class="history-item" onclick="viewReport(${report.id})" role="button" tabindex="0" aria-label="View report ${report.filename}">
                <div class="history-icon">
                    <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
                        <path d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                    </svg>
                </div>
                <div class="history-content">
                    <h4 class="history-title">${report.filename}</h4>
                    <p class="history-meta">
                        <span>${formatDate(report.created_at)}</span>
                        <span class="status-badge ${report.status}">${report.status}</span>
                    </p>
                </div>
                <div class="history-scores">
                    <span class="score-mini">C: ${report.compliance_score || '--'}%</span>
                    <span class="score-mini">G: ${report.grammar_score || '--'}%</span>
                    <span class="score-mini">F: ${report.formatting_score || '--'}%</span>
                </div>
            </div>
        `).join('');

    } catch (error) {
        hideSkeleton(historyList);
        showToast('Failed to load history', 'error');
        historyList.innerHTML = '<p class="error-message">Failed to load history. Please try again.</p>';
    }
}

// View report from history
async function viewReport(reportId) {
    currentReportId = reportId;
    switchView('upload');

    showLoading('Loading report...');

    try {
        const data = await apiClient.get(API_ENDPOINTS.REPORT_DETAIL(reportId));
        const report = data.data;

        hideLoading();

        if (report.status === 'failed') {
            showProcessingError(report.error_message || 'Analysis failed', reportId);
        } else if (report.status === 'completed') {
            loadCompletedReport(reportId);
        } else {
            // Still processing
            document.getElementById('uploadZone').style.display = 'none';
            document.getElementById('uploadProgress').style.display = 'block';
            startReportPolling(reportId);
        }

    } catch (error) {
        hideLoading();
        showToast('Failed to load report', 'error');
    }
}

// Reset upload
function resetUpload() {
    clearPolling();
    currentReportId = null;
    currentFilter = 'all';

    document.getElementById('uploadZone').style.display = 'flex';
    document.getElementById('uploadProgress').style.display = 'none';
    document.getElementById('resultsSection').style.display = 'none';
    document.getElementById('fileInput').value = '';
}

// Download summary
async function downloadSummary() {
    if (!currentReportId) return;

    const btn = event.target.closest('button');
    setButtonLoading(btn, true);

    try {
        const response = await fetch(`${API_BASE_URL}${API_ENDPOINTS.DOWNLOAD_PDF(currentReportId)}`, {
            headers: {
                'Authorization': `Bearer ${apiClient.getAuthToken()}`
            }
        });

        if (!response.ok) throw new Error('Download failed');

        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `report_${currentReportId}_summary.pdf`;
        document.body.appendChild(a);
        a.click();
        window.URL.revokeObjectURL(url);
        document.body.removeChild(a);

        showToast('Summary downloaded successfully', 'success');

    } catch (error) {
        showToast('Failed to download summary', 'error');
    } finally {
        setButtonLoading(btn, false);
    }
}

// Chat functionality
function setupChat() {
    const chatForm = document.getElementById('chatForm');
    const chatInput = document.getElementById('chatInput');
    const chatMessages = document.getElementById('chatMessages');

    chatForm.addEventListener('submit', async (e) => {
        e.preventDefault();

        const message = chatInput.value.trim();
        if (!message || !currentReportId) return;

        // Add user message
        addChatMessage(message, 'user');
        chatInput.value = '';

        try {
            const data = await apiClient.post(API_ENDPOINTS.CHAT, {
                report_id: currentReportId,
                message: message
            });

            // Add AI response
            addChatMessage(data.data.response, 'assistant');

        } catch (error) {
            showToast('Failed to send message', 'error');
        }
    });
}

function addChatMessage(message, role) {
    const chatMessages = document.getElementById('chatMessages');
    const messageDiv = document.createElement('div');
    messageDiv.className = `chat-message ${role}`;
    messageDiv.innerHTML = `
        <div class="message-content">${message}</div>
        <div class="message-time">${new Date().toLocaleTimeString()}</div>
    `;
    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function toggleChat() {
    const chatbot = document.getElementById('chatbot');
    chatbot.classList.toggle('expanded');
}

// Utility functions
function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
}

function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
}

// Logout handler
function handleLogout() {
    clearPolling();
    logout();
}
