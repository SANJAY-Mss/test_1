/**
 * Empty State Components
 * Reusable empty state templates
 */

const EmptyStates = {
    /**
     * No reports uploaded
     */
    noReports: () => `
        <div class="empty-state">
            <div class="empty-state-icon">
                <svg width="64" height="64" viewBox="0 0 64 64" fill="none">
                    <path d="M32 8L52 18V46L32 56L12 46V18L32 8Z" stroke="currentColor" stroke-width="3" stroke-linejoin="round"/>
                    <path d="M32 24V40M24 32H40" stroke="currentColor" stroke-width="3" stroke-linecap="round"/>
                </svg>
            </div>
            <h3 class="empty-state-title">No Reports Yet</h3>
            <p class="empty-state-description">
                Upload your first project report to get started with AI-powered analysis
            </p>
            <button class="empty-state-action" onclick="switchView('upload')">
                <svg width="18" height="18" viewBox="0 0 20 20" fill="none">
                    <path d="M10 5v10m-5-5h10" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                </svg>
                Upload Report
            </button>
        </div>
    `,

    /**
     * No errors found
     */
    noErrors: () => `
        <div class="empty-state">
            <div class="empty-state-icon">
                <svg width="64" height="64" viewBox="0 0 64 64" fill="none">
                    <circle cx="32" cy="32" r="24" stroke="currentColor" stroke-width="3"/>
                    <path d="M20 32L28 40L44 24" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
                </svg>
            </div>
            <h3 class="empty-state-title">No Issues Found</h3>
            <p class="empty-state-description">
                Great job! Your report meets all the requirements
            </p>
        </div>
    `,

    /**
     * No chat history
     */
    noChat: () => `
        <div class="empty-state">
            <div class="empty-state-icon">
                <svg width="64" height="64" viewBox="0 0 64 64" fill="none">
                    <path d="M24 32h.01M32 32h.01M40 32h.01M28 48H16a4 4 0 01-4-4V20a4 4 0 014-4h32a4 4 0 014 4v24a4 4 0 01-4 4h-8l-8 8v-8z" stroke="currentColor" stroke-width="3" stroke-linecap="round"/>
                </svg>
            </div>
            <h3 class="empty-state-title">No Messages Yet</h3>
            <p class="empty-state-description">
                Start a conversation with the AI assistant about your report
            </p>
        </div>
    `,

    /**
     * Analysis failed with retry button
     */
    analysisFailed: (reportId, errorMessage) => `
        <div class="empty-state">
            <div class="empty-state-icon" style="color: #ef4444;">
                <svg width="64" height="64" viewBox="0 0 64 64" fill="none">
                    <circle cx="32" cy="32" r="24" stroke="currentColor" stroke-width="3"/>
                    <path d="M32 20V36M32 44V44.5" stroke="currentColor" stroke-width="3" stroke-linecap="round"/>
                </svg>
            </div>
            <h3 class="empty-state-title">Analysis Failed</h3>
            <p class="empty-state-description">
                ${errorMessage || 'An error occurred during analysis. Please try again.'}
            </p>
            <button class="empty-state-action" onclick="retryAnalysis(${reportId})">
                <svg width="18" height="18" viewBox="0 0 20 20" fill="none">
                    <path d="M4 12a8 8 0 1114.32-4M18 4v4h-4" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                </svg>
                Try Again
            </button>
        </div>
    `,

    /**
     * Loading skeleton for history
     */
    historySkeleton: () => `
        <div class="skeleton-list">
            ${Array(5).fill(`
                <div class="skeleton-list-item">
                    <div class="skeleton-avatar"></div>
                    <div class="skeleton-content">
                        <div class="skeleton-line"></div>
                        <div class="skeleton-line short"></div>
                    </div>
                </div>
            `).join('')}
        </div>
    `,

    /**
     * Loading skeleton for report details
     */
    reportSkeleton: () => `
        <div class="skeleton-card">
            <div class="skeleton-header"></div>
            <div class="skeleton-line"></div>
            <div class="skeleton-line"></div>
            <div class="skeleton-line short"></div>
        </div>
    `
};

// Export for use in other modules
if (typeof module !== 'undefined' && module.exports) {
    module.exports = { EmptyStates };
}
