/**
 * ProductIntel — Frontend Logic
 *
 * Handles:
 *   - Dark / light mode toggle with localStorage persistence
 *   - Sidebar toggle for mobile
 *   - AJAX live search with debounce
 *   - Scrape button loading state
 *   - Chart.js color configuration
 *   - Auto-dismiss flash messages
 */

// ═══════════════════════════════════════════════════════════════════════════
// THEME TOGGLE
// ═══════════════════════════════════════════════════════════════════════════

const themeToggle = document.getElementById('theme-toggle');
const themeIcon = document.getElementById('theme-icon');
const themeLabel = document.getElementById('theme-label');
const html = document.documentElement;

function setTheme(theme) {
    html.setAttribute('data-theme', theme);
    localStorage.setItem('theme', theme);

    if (theme === 'dark') {
        themeIcon.className = 'bi bi-moon-fill';
        themeLabel.textContent = 'Dark Mode';
    } else {
        themeIcon.className = 'bi bi-sun-fill';
        themeLabel.textContent = 'Light Mode';
    }
}

// Initialize theme from localStorage
const savedTheme = localStorage.getItem('theme') || 'dark';
setTheme(savedTheme);

themeToggle.addEventListener('click', () => {
    const current = html.getAttribute('data-theme');
    setTheme(current === 'dark' ? 'light' : 'dark');
});


// ═══════════════════════════════════════════════════════════════════════════
// SIDEBAR TOGGLE (Mobile)
// ═══════════════════════════════════════════════════════════════════════════

const sidebar = document.getElementById('sidebar');
const sidebarToggleBtn = document.getElementById('sidebar-toggle');
const sidebarOverlay = document.getElementById('sidebar-overlay');

if (sidebarToggleBtn) {
    sidebarToggleBtn.addEventListener('click', () => {
        sidebar.classList.toggle('open');
    });
}

if (sidebarOverlay) {
    sidebarOverlay.addEventListener('click', () => {
        sidebar.classList.remove('open');
    });
}


// ═══════════════════════════════════════════════════════════════════════════
// AUTO-DISMISS FLASH MESSAGES
// ═══════════════════════════════════════════════════════════════════════════

document.querySelectorAll('.flash-alert').forEach(alert => {
    setTimeout(() => {
        alert.style.opacity = '0';
        alert.style.transform = 'translateY(-12px)';
        setTimeout(() => alert.remove(), 300);
    }, 5000);
});


// ═══════════════════════════════════════════════════════════════════════════
// AJAX LIVE SEARCH
// ═══════════════════════════════════════════════════════════════════════════

function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

const searchInput = document.getElementById('live-search-input');
const searchResults = document.getElementById('live-search-results');

if (searchInput && searchResults) {
    const performSearch = debounce(async (query) => {
        if (query.length < 2) {
            searchResults.innerHTML = '';
            return;
        }

        try {
            const response = await fetch(`/search/ajax?q=${encodeURIComponent(query)}`);
            const data = await response.json();

            if (data.products.length === 0) {
                searchResults.innerHTML = `
                    <div class="empty-state" style="padding: 40px 20px;">
                        <i class="bi bi-search"></i>
                        <h3>No results found</h3>
                        <p>Try a different search term</p>
                    </div>
                `;
                return;
            }

            searchResults.innerHTML = data.products.map(product => `
                <a href="/products/${product.id}" class="product-card animate-in" style="text-decoration: none;">
                    <img src="${product.image_url || ''}" alt="${product.title}" class="product-card-image"
                         onerror="this.src='data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 width=%22200%22 height=%22200%22 fill=%22%2364748b%22 viewBox=%220 0 16 16%22%3E%3Cpath d=%22M8 1a2.5 2.5 0 0 1 2.5 2.5V4h-5v-.5A2.5 2.5 0 0 1 8 1zm3.5 3v-.5a3.5 3.5 0 1 0-7 0V4H1v10a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V4h-3.5z%22/%3E%3C/svg%3E'">
                    <div class="product-card-body">
                        <span class="product-card-category">${product.category || ''}</span>
                        ${product.brand ? `<span class="brand-badge">${product.brand}</span>` : ''}
                        <h3 class="product-card-title">${product.title}</h3>
                        <p class="product-card-description">${product.description || ''}</p>
                        <div class="product-card-footer">
                            <span class="product-price">
                                <span class="currency">₹</span>${Number(product.price).toLocaleString('en-IN')}
                            </span>
                            <div class="product-rating">
                                ${generateStars(product.rating)}
                                <span class="review-count">(${product.reviews || 0})</span>
                            </div>
                        </div>
                    </div>
                </a>
            `).join('');

        } catch (error) {
            console.error('Search error:', error);
        }
    }, 300);

    searchInput.addEventListener('input', (e) => {
        performSearch(e.target.value.trim());
    });
}


// ═══════════════════════════════════════════════════════════════════════════
// STAR RATING GENERATOR
// ═══════════════════════════════════════════════════════════════════════════

function generateStars(rating) {
    if (!rating) return '<span class="text-muted-custom" style="font-size: 12px;">No rating</span>';

    const fullStars = Math.floor(rating);
    const emptyStars = 5 - fullStars;

    let stars = '<div class="star-rating">';
    for (let i = 0; i < fullStars; i++) {
        stars += '<i class="bi bi-star-fill star"></i>';
    }
    for (let i = 0; i < emptyStars; i++) {
        stars += '<i class="bi bi-star star empty"></i>';
    }
    stars += '</div>';
    return stars;
}


// ═══════════════════════════════════════════════════════════════════════════
// SCRAPE BUTTON LOADING STATE
// ═══════════════════════════════════════════════════════════════════════════

const scrapeForm = document.getElementById('scrape-form');
const scrapeBtn = document.getElementById('scrape-btn');

if (scrapeForm && scrapeBtn) {
    scrapeForm.addEventListener('submit', () => {
        scrapeBtn.classList.add('loading');
        scrapeBtn.disabled = true;
    });
}


// ═══════════════════════════════════════════════════════════════════════════
// CHART.JS HELPERS
// ═══════════════════════════════════════════════════════════════════════════

/**
 * Get Chart.js-compatible colors based on the current theme.
 */
function getChartColors() {
    const isDark = html.getAttribute('data-theme') === 'dark';
    return {
        textColor: isDark ? '#f1f5f9' : '#0f172a',
        gridColor: isDark ? 'rgba(51, 65, 85, 0.3)' : 'rgba(0, 0, 0, 0.08)',
        bgColors: [
            'rgba(59, 130, 246, 0.8)',
            'rgba(16, 185, 129, 0.8)',
            'rgba(245, 158, 11, 0.8)',
            'rgba(239, 68, 68, 0.8)',
            'rgba(139, 92, 246, 0.8)',
            'rgba(6, 182, 212, 0.8)',
            'rgba(236, 72, 153, 0.8)',
        ],
        borderColors: [
            '#3b82f6', '#10b981', '#f59e0b',
            '#ef4444', '#8b5cf6', '#06b6d4', '#ec4899',
        ],
    };
}

/**
 * Get default Chart.js options matching the dashboard theme.
 */
function getDefaultChartOptions(title = '') {
    const colors = getChartColors();
    return {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
            title: {
                display: !!title,
                text: title,
                color: colors.textColor,
                font: { size: 14, weight: '700', family: 'Inter' },
                padding: { bottom: 16 },
            },
            legend: {
                labels: {
                    color: colors.textColor,
                    font: { family: 'Inter', size: 12 },
                    padding: 16,
                },
            },
            tooltip: {
                backgroundColor: 'rgba(15, 23, 42, 0.95)',
                titleColor: '#f1f5f9',
                bodyColor: '#94a3b8',
                borderColor: 'rgba(51, 65, 85, 0.5)',
                borderWidth: 1,
                cornerRadius: 8,
                padding: 12,
                titleFont: { family: 'Inter', weight: '600' },
                bodyFont: { family: 'Inter' },
            },
        },
        scales: {
            x: {
                ticks: { color: colors.textColor, font: { family: 'Inter', size: 11 } },
                grid: { color: colors.gridColor },
            },
            y: {
                ticks: { color: colors.textColor, font: { family: 'Inter', size: 11 } },
                grid: { color: colors.gridColor },
            },
        },
    };
}


/**
 * Fetch chart data from the server and render a Chart.js chart.
 */
async function loadChart(canvasId, chartType, dataUrl, title = '') {
    const canvas = document.getElementById(canvasId);
    if (!canvas) return;

    try {
        const response = await fetch(dataUrl);
        const data = await response.json();

        if (!data.labels && !data.values && !data.counts) return;

        const colors = getChartColors();
        const options = getDefaultChartOptions(title);

        let config;

        if (chartType === 'bar') {
            config = {
                type: 'bar',
                data: {
                    labels: data.labels || [],
                    datasets: [{
                        label: title,
                        data: data.values || [],
                        backgroundColor: colors.bgColors,
                        borderColor: colors.borderColors,
                        borderWidth: 1,
                        borderRadius: 6,
                    }],
                },
                options: options,
            };
        } else if (chartType === 'doughnut' || chartType === 'pie') {
            config = {
                type: chartType,
                data: {
                    labels: data.labels || [],
                    datasets: [{
                        data: data.values || [],
                        backgroundColor: colors.bgColors,
                        borderColor: 'transparent',
                        borderWidth: 2,
                    }],
                },
                options: {
                    ...options,
                    scales: {},  // Remove scales for pie/doughnut
                    cutout: chartType === 'doughnut' ? '60%' : 0,
                },
            };
        } else if (chartType === 'horizontalBar') {
            config = {
                type: 'bar',
                data: {
                    labels: data.labels || [],
                    datasets: [{
                        label: title,
                        data: data.values || [],
                        backgroundColor: colors.bgColors,
                        borderColor: colors.borderColors,
                        borderWidth: 1,
                        borderRadius: 6,
                    }],
                },
                options: {
                    ...options,
                    indexAxis: 'y',
                },
            };
        } else if (chartType === 'brandComparison') {
            config = {
                type: 'bar',
                data: {
                    labels: data.labels || [],
                    datasets: [
                        {
                            label: 'Product Count',
                            data: data.counts || [],
                            backgroundColor: 'rgba(59, 130, 246, 0.8)',
                            borderColor: '#3b82f6',
                            borderWidth: 1,
                            borderRadius: 6,
                            yAxisID: 'y',
                        },
                        {
                            label: 'Avg Price (₹)',
                            data: data.prices || [],
                            backgroundColor: 'rgba(16, 185, 129, 0.8)',
                            borderColor: '#10b981',
                            borderWidth: 1,
                            borderRadius: 6,
                            yAxisID: 'y1',
                        },
                    ],
                },
                options: {
                    ...options,
                    scales: {
                        ...options.scales,
                        y1: {
                            type: 'linear',
                            position: 'right',
                            ticks: {
                                color: colors.textColor,
                                font: { family: 'Inter', size: 11 },
                                callback: val => '₹' + val.toLocaleString('en-IN'),
                            },
                            grid: { display: false },
                        },
                    },
                },
            };
        } else {
            // Line chart (default)
            config = {
                type: 'line',
                data: {
                    labels: data.labels || [],
                    datasets: [{
                        label: title,
                        data: data.values || [],
                        borderColor: '#3b82f6',
                        backgroundColor: 'rgba(59, 130, 246, 0.1)',
                        fill: true,
                        tension: 0.4,
                        pointRadius: 4,
                        pointHoverRadius: 6,
                    }],
                },
                options: options,
            };
        }

        new Chart(canvas, config);

    } catch (error) {
        console.error(`Failed to load chart ${canvasId}:`, error);
    }
}


// ═══════════════════════════════════════════════════════════════════════════
// PRICE HISTORY CHART (Product Detail Page)
// ═══════════════════════════════════════════════════════════════════════════

function renderPriceHistoryChart(canvasId, priceData) {
    const canvas = document.getElementById(canvasId);
    if (!canvas || !priceData || priceData.length === 0) return;

    const colors = getChartColors();
    const labels = priceData.map(d => {
        const date = new Date(d.recorded_at);
        return date.toLocaleDateString('en-IN', { day: 'numeric', month: 'short' });
    });
    const prices = priceData.map(d => d.price);

    new Chart(canvas, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                label: 'Price (₹)',
                data: prices,
                borderColor: '#3b82f6',
                backgroundColor: 'rgba(59, 130, 246, 0.1)',
                fill: true,
                tension: 0.4,
                pointRadius: 5,
                pointHoverRadius: 8,
                pointBackgroundColor: '#3b82f6',
                pointBorderColor: '#fff',
                pointBorderWidth: 2,
            }],
        },
        options: {
            ...getDefaultChartOptions('Price History'),
            plugins: {
                ...getDefaultChartOptions('Price History').plugins,
                tooltip: {
                    ...getDefaultChartOptions().plugins.tooltip,
                    callbacks: {
                        label: (ctx) => `₹${ctx.parsed.y.toLocaleString('en-IN')}`,
                    },
                },
            },
        },
    });
}


// ═══════════════════════════════════════════════════════════════════════════
// SORT FORM AUTO-SUBMIT
// ═══════════════════════════════════════════════════════════════════════════

document.querySelectorAll('.sort-select').forEach(select => {
    select.addEventListener('change', () => {
        select.closest('form').submit();
    });
});
