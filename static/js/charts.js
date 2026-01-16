/**
 * Chart.js Visualization Functions
 * WHY: Centralized chart creation for performance reports
 */

// Store chart instances to allow destruction/recreation
let chartInstances = {};

/**
 * Create trend chart (line chart over time)
 * WHY: Shows performance trends, critical for preventive maintenance
 */
function createTrendChart(canvasId, trendData, parameter) {
    // Destroy existing chart if present
    if (chartInstances[canvasId]) {
        chartInstances[canvasId].destroy();
    }
    
    const ctx = document.getElementById(canvasId).getContext('2d');
    
    const parameterLabels = {
        'decay_positive': '+Decay (seconds)',
        'decay_negative': '-Decay (seconds)',
        'balance_positive': '+Balance (volts)',
        'balance_negative': '-Balance (volts)'
    };
    
    chartInstances[canvasId] = new Chart(ctx, {
        type: 'line',
        data: {
            labels: trendData.dates,
            datasets: [{
                label: parameterLabels[parameter] || parameter,
                data: trendData.values,
                borderColor: 'rgb(75, 192, 192)',
                backgroundColor: 'rgba(75, 192, 192, 0.1)',
                tension: 0.1,
                fill: true,
                pointRadius: 4,
                pointHoverRadius: 6
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                title: {
                    display: true,
                    text: 'Performance Trend Over Time',
                    font: { size: 16 }
                },
                legend: {
                    display: true,
                    position: 'top'
                },
                tooltip: {
                    mode: 'index',
                    intersect: false,
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    title: {
                        display: true,
                        text: parameterLabels[parameter] || parameter
                    }
                },
                x: {
                    title: {
                        display: true,
                        text: 'Measurement Date'
                    }
                }
            }
        }
    });
}

/**
 * Create histogram (distribution chart)
 * WHY: Shows data distribution, helps identify outliers and process capability
 */
function createHistogramChart(canvasId, histogramData) {
    if (chartInstances[canvasId]) {
        chartInstances[canvasId].destroy();
    }
    
    const ctx = document.getElementById(canvasId).getContext('2d');
    
    chartInstances[canvasId] = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: histogramData.bins.map(b => b.toFixed(2)),
            datasets: [{
                label: 'Frequency',
                data: histogramData.counts,
                backgroundColor: 'rgba(54, 162, 235, 0.6)',
                borderColor: 'rgba(54, 162, 235, 1)',
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                title: {
                    display: true,
                    text: 'Data Distribution (Histogram)',
                    font: { size: 16 }
                },
                legend: {
                    display: false
                },
                tooltip: {
                    callbacks: {
                        title: function(context) {
                            return `Range: ${context[0].label}`;
                        },
                        label: function(context) {
                            return `Count: ${context.parsed.y}`;
                        }
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        precision: 0
                    },
                    title: {
                        display: true,
                        text: 'Frequency'
                    }
                },
                x: {
                    title: {
                        display: true,
                        text: 'Value Range'
                    }
                }
            }
        }
    });
}

/**
 * Create control chart
 * WHY: Shows process control (mean, UCL, LCL) - fundamental to SPC
 */
function createControlChart(canvasId, controlData) {
    if (chartInstances[canvasId]) {
        chartInstances[canvasId].destroy();
    }
    
    const ctx = document.getElementById(canvasId).getContext('2d');
    
    // Create arrays for control limits (same length as data)
    const meanLine = new Array(controlData.values.length).fill(controlData.mean);
    const uclLine = controlData.ucl ? new Array(controlData.values.length).fill(controlData.ucl) : null;
    const lclLine = controlData.lcl ? new Array(controlData.values.length).fill(controlData.lcl) : null;
    
    const datasets = [
        {
            label: 'Measurements',
            data: controlData.values,
            borderColor: 'rgb(75, 192, 192)',
            backgroundColor: 'rgba(75, 192, 192, 0.5)',
            pointRadius: 5,
            pointHoverRadius: 7,
            type: 'scatter',
            showLine: true
        },
        {
            label: `Mean (${controlData.mean.toFixed(2)})`,
            data: meanLine,
            borderColor: 'rgb(54, 162, 235)',
            borderWidth: 2,
            borderDash: [5, 5],
            pointRadius: 0,
            fill: false
        }
    ];
    
    // Add UCL if available
    if (uclLine) {
        datasets.push({
            label: `UCL (${controlData.ucl.toFixed(2)})`,
            data: uclLine,
            borderColor: 'rgb(255, 99, 132)',
            borderWidth: 2,
            borderDash: [10, 5],
            pointRadius: 0,
            fill: false
        });
    }
    
    // Add LCL if available
    if (lclLine) {
        datasets.push({
            label: `LCL (${controlData.lcl.toFixed(2)})`,
            data: lclLine,
            borderColor: 'rgb(255, 99, 132)',
            borderWidth: 2,
            borderDash: [10, 5],
            pointRadius: 0,
            fill: false
        });
    }
    
    chartInstances[canvasId] = new Chart(ctx, {
        type: 'line',
        data: {
            labels: controlData.dates,
            datasets: datasets
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                title: {
                    display: true,
                    text: 'Control Chart (Mean ± 3σ)',
                    font: { size: 16 }
                },
                legend: {
                    display: true,
                    position: 'top'
                },
                tooltip: {
                    mode: 'index',
                    intersect: false,
                }
            },
            scales: {
                y: {
                    title: {
                        display: true,
                        text: 'Value'
                    }
                },
                x: {
                    title: {
                        display: true,
                        text: 'Measurement Date'
                    },
                    ticks: {
                        maxRotation: 45,
                        minRotation: 45
                    }
                }
            }
        }
    });
}

/**
 * Destroy all chart instances
 * WHY: Prevents memory leaks when switching between reports
 */
function destroyAllCharts() {
    for (let canvasId in chartInstances) {
        if (chartInstances[canvasId]) {
            chartInstances[canvasId].destroy();
        }
    }
    chartInstances = {};
}

/**
 * WHY this file structure:
 * - Chart.js configuration: Provides professional, interactive charts
 * - Responsive charts: maintainAspectRatio: false allows container control
 * - Chart destruction: Prevents memory leaks and canvas reuse issues
 * - Customization: Each chart type optimized for its purpose
 * - Statistical focus: Control chart follows SPC best practices
 * - User-friendly: Tooltips, legends, and labels provide context
 */