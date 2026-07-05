/**
 * Generic function to load and render Chart.js charts for the analytics dashboard
 * @param {string} canvasId - The ID of the canvas element
 * @param {string} type - Chart type ('bar', 'horizontalBar', 'line', 'pie', 'brandComparison')
 * @param {string} endpoint - API endpoint to fetch data
 * @param {string} label - Chart dataset label
 */
async function loadChart(canvasId, type, endpoint, label) {
    try {
        const response = await fetch(endpoint);
        const data = await response.json();
        
        if (!data || data.error || !data.labels || data.labels.length === 0) {
            console.warn(`No data for chart: ${canvasId}`);
            return;
        }

        const canvas = document.getElementById(canvasId);
        if (!canvas) return;
        
        const ctx = canvas.getContext('2d');
        
        let chartType = type;
        if (type === 'horizontalBar') {
            chartType = 'bar'; // Chart.js 3+ uses 'bar' with indexAxis: 'y'
        }
        
        const config = {
            type: chartType === 'brandComparison' ? 'bar' : chartType,
            data: {
                labels: data.labels,
                datasets: []
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'top',
                    }
                }
            }
        };

        if (type === 'horizontalBar') {
            config.options.indexAxis = 'y';
        }

        if (type === 'brandComparison') {
            // Brand comparison has two datasets: counts and prices
            config.data.datasets.push({
                label: 'Product Count',
                data: data.counts,
                backgroundColor: 'rgba(173, 198, 255, 0.7)',
                borderColor: 'rgba(173, 198, 255, 1)',
                borderWidth: 1,
                yAxisID: 'y'
            });
            config.data.datasets.push({
                label: 'Average Price (₹)',
                data: data.prices,
                type: 'line',
                backgroundColor: 'rgba(0, 244, 254, 0.7)',
                borderColor: 'rgba(0, 244, 254, 1)',
                borderWidth: 2,
                yAxisID: 'y1'
            });
            config.options.scales = {
                y: {
                    type: 'linear',
                    display: true,
                    position: 'left',
                },
                y1: {
                    type: 'linear',
                    display: true,
                    position: 'right',
                    grid: {
                        drawOnChartArea: false,
                    },
                },
            };
        } else {
            // Standard chart
            config.data.datasets.push({
                label: label,
                data: data.values,
                backgroundColor: 'rgba(173, 198, 255, 0.7)',
                borderColor: 'rgba(173, 198, 255, 1)',
                borderWidth: 1
            });
        }

        new Chart(ctx, config);

    } catch (error) {
        console.error(`Error loading chart ${canvasId}:`, error);
    }
}

/**
 * Render Price History chart on the Product Detail page
 */
function renderPriceHistoryChart(canvasId, data) {
    const canvas = document.getElementById(canvasId);
    if (!canvas) return;
    
    const ctx = canvas.getContext('2d');
    
    // data is expected to be an array of {recorded_at: string, price: number}
    const labels = data.map(d => d.recorded_at ? d.recorded_at.substring(0, 10) : (d.date || ''));
    const values = data.map(d => d.price);
    
    new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                label: 'Price (₹)',
                data: values,
                backgroundColor: 'rgba(0, 244, 254, 0.1)',
                borderColor: 'rgba(0, 244, 254, 1)',
                borderWidth: 2,
                fill: true,
                tension: 0.4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: {
                    beginAtZero: false
                }
            }
        }
    });
}
