/**
 * Loading System
 * Full-page overlay, button spinners, and section loaders
 */

class LoadingManager {
    constructor() {
        this.overlay = null;
        this.init();
    }

    init() {
        // Create full-page loading overlay
        this.overlay = document.createElement('div');
        this.overlay.id = 'loading-overlay';
        this.overlay.className = 'loading-overlay';
        this.overlay.innerHTML = `
            <div class="loading-spinner">
                <div class="spinner"></div>
                <p class="loading-text">Loading...</p>
            </div>
        `;
        document.body.appendChild(this.overlay);
    }

    /**
     * Show full-page loading overlay
     */
    show(message = 'Loading...') {
        const textElement = this.overlay.querySelector('.loading-text');
        if (textElement) {
            textElement.textContent = message;
        }
        this.overlay.classList.add('active');
        document.body.style.overflow = 'hidden';
    }

    /**
     * Hide full-page loading overlay
     */
    hide() {
        this.overlay.classList.remove('active');
        document.body.style.overflow = '';
    }

    /**
     * Set button loading state
     */
    setButtonLoading(button, loading = true) {
        if (loading) {
            button.disabled = true;
            button.dataset.originalText = button.innerHTML;
            button.innerHTML = `
                <span class="button-spinner"></span>
                <span>${button.dataset.loadingText || 'Loading...'}</span>
            `;
            button.classList.add('loading');
        } else {
            button.disabled = false;
            button.innerHTML = button.dataset.originalText || button.innerHTML;
            button.classList.remove('loading');
            delete button.dataset.originalText;
        }
    }

    /**
     * Show skeleton loader in container
     */
    showSkeleton(container, type = 'default') {
        const skeletons = {
            default: `
                <div class="skeleton-loader">
                    <div class="skeleton-line"></div>
                    <div class="skeleton-line"></div>
                    <div class="skeleton-line short"></div>
                </div>
            `,
            card: `
                <div class="skeleton-card">
                    <div class="skeleton-header"></div>
                    <div class="skeleton-line"></div>
                    <div class="skeleton-line"></div>
                    <div class="skeleton-line short"></div>
                </div>
            `,
            list: `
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
            table: `
                <div class="skeleton-table">
                    ${Array(5).fill(`
                        <div class="skeleton-row">
                            <div class="skeleton-cell"></div>
                            <div class="skeleton-cell"></div>
                            <div class="skeleton-cell"></div>
                        </div>
                    `).join('')}
                </div>
            `
        };

        container.innerHTML = skeletons[type] || skeletons.default;
        container.classList.add('loading-skeleton');
    }

    /**
     * Hide skeleton loader
     */
    hideSkeleton(container) {
        container.classList.remove('loading-skeleton');
    }
}

// Create global instance
const loadingManager = new LoadingManager();

// Global convenience functions
window.showLoading = (message) => loadingManager.show(message);
window.hideLoading = () => loadingManager.hide();
window.setButtonLoading = (button, loading) => loadingManager.setButtonLoading(button, loading);
window.showSkeleton = (container, type) => loadingManager.showSkeleton(container, type);
window.hideSkeleton = (container) => loadingManager.hideSkeleton(container);

// Export for use in other modules
if (typeof module !== 'undefined' && module.exports) {
    module.exports = { LoadingManager, loadingManager };
}
