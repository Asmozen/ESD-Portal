/**
 * Report Generation and Display Logic
 * WHY: Handles report configuration, data fetching, and rendering
 */

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    loadIonizers();
    setupEventListeners();
    updateFormVisibility();
});

/**
 * Load ionizers for filter dropdown
 */
async function loadIonizers() {
    try {
        const response = await fetch('/api/ionizer/list');
        const data = await response.json();
        
        if (data.success) {
            const select = document.getElementById('report-ionizer');
            select.innerHTML = '<option value="">All Ionizers</option>';
            
            data.ionizers.forEach(ionizer => {
                const option = document.createElement('option');
                option.value = ionizer.ionizer_id;
                option.textContent = ionizer.ionizer_id;
                if (ionizer.location) {
                    option.textContent += ` (${ionizer.location})`;
                }
                select.appendChild(option);
            });
        }
    } catch (error) {
        console.error('Error loading ionizers:', error);
    }
}

/**
 * Setup event listeners
 */
function setupEventListeners() {
    // Report type change - show/hide relevant fields
    document.getElementById('report-type').addEventListener('change', updateFormVisibility);
    
    // Generate report button
    document.getElementById('generate-report-btn').addEventListener('click', generateReport);
    
    // Clear dates button
    document.getElementById('clear-dates-btn').addEventListener('click', function() {
        document.getElementById('start-date').value = '';
        document.getElementById('end-date').value = '';
    });
}

/**
 * Update form field visibility based on report type
 * WHY: Performance reports need parameter selection, checklist reports don't
 */
function updateFormVisibility() {
    const reportType = document.getElementById('report-type').value;
    const parameterContainer = document.getElementById('parameter-container');
    const ionizerContainer = document.getElementById('ionizer-filter-container');
    
    if (reportType === 'performance') {
        parameterContainer.style.display = 'block';
        ionizerContainer.style.display = 'block';
    } else {
        parameterContainer.style.display = 'none';
        ionizerContainer.style.display = 'none';
    }
}

/**
 * Generate report based on selected configuration
 */
async function generateReport() {
    const reportType = document.getElementById('report-type').value;
    
    // Show loading state
    showLoadingState();
    
    try {
        if (reportType === 'performance') {
            await generatePerformanceReport();
        } else if (reportType === 'checklist') {
            await generateChecklistReport();
        }
    } catch (error) {
        console.error('Error generating report:', error);
        showError('Error generating report. Please try again.');
    }
}

/**
 * Generate performance report with charts
 */
async function generatePerformanceReport() {
    const frequency = document.getElementById('report-frequency').value;
    const ionizerId = document.getElementById('report-ionizer').value;
    const parameter = document.getElementById('report-parameter').value;
    const startDate = document.getElementById('start-date').value;
    const endDate = document.getElementById('end-date').value;
    
    // Build query string
    let url = `/api/report/performance?frequency=${frequency}&parameter=${parameter}`;
    if (ionizerId) url += `&ionizer_id=${ionizerId}`;
    if (startDate) url += `&start_date=${startDate}`;
    if (endDate) url += `&end_date=${endDate}`;
    
    const response = await fetch(url);
    const result = await response.json();
    
    if (!result.success) {
        showError(result.message || 'Error fetching performance data');
        return;
    }
    
    if (!result.data) {
        showNoDataMessage();
        return;
    }
    
    renderPerformanceReport(result.data);
}

/**
 * Render performance report with charts
 */
function renderPerformanceReport(data) {
    const output = document.getElementById('report-output');
    
    const parameterLabels = {
        'decay_positive': '+Decay',
        'decay_negative': '-Decay',
        'balance_positive': '+Balance',
        'balance_negative': '-Balance'
    };
    
    const paramLabel = parameterLabels[data.parameter] || data.parameter;
    
    output.innerHTML = `
        <div class="card shadow-sm mb-4">
            <div class="card-body">
                <h5 class="card-title">Performance Report Summary</h5>
                <div class="row text-center">
                    <div class="col-md-3">
                        <h4 class="text-primary">${data.record_count}</h4>
                        <p class="text-muted">Total Records</p>
                    </div>
                    <div class="col-md-3">
                        <h4 class="text-success">${data.summary[data.parameter].mean}</h4>
                        <p class="text-muted">Mean</p>
                    </div>
                    <div class="col-md-3">
                        <h4 class="text-info">${data.summary[data.parameter].std_dev || 'N/A'}</h4>
                        <p class="text-muted">Std Dev</p>
                    </div>
                    <div class="col-md-3">
                        <h4 class="text-warning">${data.summary[data.parameter].min} - ${data.summary[data.parameter].max}</h4>
                        <p class="text-muted">Range</p>
                    </div>
                </div>
            </div>
        </div>
        
        <div class="row">
            <!-- Trend Chart -->
            <div class="col-lg-12">
                <div class="chart-wrapper">
                    <h6>Trend Analysis</h6>
                    <div class="chart-container">
                        <canvas id="trend-chart"></canvas>
                    </div>
                </div>
            </div>
            
            <!-- Control Chart -->
            <div class="col-lg-12">
                <div class="chart-wrapper">
                    <h6>Control Chart</h6>
                    <div class="chart-container">
                        <canvas id="control-chart"></canvas>
                    </div>
                </div>
            </div>
            
            <!-- Histogram -->
            <div class="col-lg-12">
                <div class="chart-wrapper">
                    <h6>Distribution Analysis</h6>
                    <div class="chart-container">
                        <canvas id="histogram-chart"></canvas>
                    </div>
                </div>
            </div>
        </div>
    `;
    
    // Wait for DOM to render, then create charts
    setTimeout(() => {
        createTrendChart('trend-chart', data.trend, data.parameter);
        createControlChart('control-chart', data.control_chart);
        createHistogramChart('histogram-chart', data.histogram);
    }, 100);
}

/**
 * Generate checklist report with PASS/FAIL
 */
async function generateChecklistReport() {
    const frequency = document.getElementById('report-frequency').value;
    const startDate = document.getElementById('start-date').value;
    const endDate = document.getElementById('end-date').value;
    
    // Build query string
    let url = `/api/report/checklist?frequency=${frequency}`;
    if (startDate) url += `&start_date=${startDate}`;
    if (endDate) url += `&end_date=${endDate}`;
    
    const response = await fetch(url);
    const result = await response.json();
    
    if (!result.success) {
        showError(result.message || 'Error fetching checklist data');
        return;
    }
    
    if (!result.data || result.data.length === 0) {
        showNoDataMessage();
        return;
    }
    
    renderChecklistReport(result.data, result.summary);
}

/**
 * Render checklist report table
 */
function renderChecklistReport(data, summary) {
    const output = document.getElementById('report-output');
    
    // Summary card
    let html = `
        <div class="card shadow-sm mb-4">
            <div class="card-body">
                <h5 class="card-title">Checklist Report Summary</h5>
                <div class="row text-center">
                    <div class="col-md-3">
                        <h4 class="text-primary">${summary.total_records}</h4>
                        <p class="text-muted">Total Inspections</p>
                    </div>
                    <div class="col-md-3">
                        <h4 class="text-success">${summary.passed}</h4>
                        <p class="text-muted">Passed</p>
                    </div>
                    <div class="col-md-3">
                        <h4 class="text-danger">${summary.failed}</h4>
                        <p class="text-muted">Failed</p>
                    </div>
                    <div class="col-md-3">
                        <h4 class="text-info">${summary.pass_rate}%</h4>
                        <p class="text-muted">Pass Rate</p>
                    </div>
                </div>
            </div>
        </div>
        
        <div class="card shadow-sm">
            <div class="card-body">
                <h5 class="card-title">Detailed Checklist</h5>
                <div class="table-responsive">
                    <table class="table table-hover">
                        <thead>
                            <tr>
                                <th>Ionizer ID</th>
                                <th>Location</th>
                                <th>Date</th>
                                <th>+Decay</th>
                                <th>-Decay</th>
                                <th>+Balance</th>
                                <th>-Balance</th>
                                <th>Status</th>
                            </tr>
                        </thead>
                        <tbody>
    `;
    
    // Table rows
    data.forEach(item => {
        const params = item.parameters;
        
        html += `
            <tr class="${item.overall_status === 'FAIL' ? 'table-danger' : ''}">
                <td><strong>${item.ionizer_id}</strong></td>
                <td>${item.location || '-'}</td>
                <td>${item.measurement_date}</td>
                <td class="${params.decay_positive.status === 'FAIL' ? 'text-danger fw-bold' : ''}">
                    ${params.decay_positive.value}s
                </td>
                <td class="${params.decay_negative.status === 'FAIL' ? 'text-danger fw-bold' : ''}">
                    ${params.decay_negative.value}s
                </td>
                <td class="${params.balance_positive.status === 'FAIL' ? 'text-danger fw-bold' : ''}">
                    ${params.balance_positive.value}V
                </td>
                <td class="${params.balance_negative.status === 'FAIL' ? 'text-danger fw-bold' : ''}">
                    ${params.balance_negative.value}V
                </td>
                <td>
                    <span class="${item.overall_status === 'PASS' ? 'status-pass' : 'status-fail'}">
                        ${item.overall_status}
                    </span>
                </td>
            </tr>
        `;
    });
    
    html += `
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    `;
    
    output.innerHTML = html;
}

/**
 * Show loading spinner
 */
function showLoadingState() {
    const output = document.getElementById('report-output');
    output.innerHTML = `
        <div class="text-center py-5">
            <div class="loading-spinner"></div>
            <p class="mt-3 text-muted">Generating report...</p>
        </div>
    `;
}

/**
 * Show error message
 */
function showError(message) {
    const output = document.getElementById('report-output');
    output.innerHTML = `
        <div class="alert alert-danger">
            <h5 class="alert-heading">Error</h5>
            <p>${message}</p>
        </div>
    `;
}

/**
 * Show no data message
 */
function showNoDataMessage() {
    const output = document.getElementById('report-output');
    output.innerHTML = `
        <div class="alert alert-info">
            <h5 class="alert-heading">No Data Found</h5>
            <p>No measurements found matching the selected criteria. Try adjusting your filters or date range.</p>
        </div>
    `;
}

/**
 * WHY this file structure:
 * - Report routing: Different report types handled by different functions
 * - Dynamic rendering: HTML generated from actual data, not templates
 * - User feedback: Loading states, error messages, no-data states
 * - Chart integration: Calls chart.js functions after DOM ready
 * - Modular approach: Each report type can be modified independently
 * - Data-driven: All content comes from API, no hardcoded values
 */