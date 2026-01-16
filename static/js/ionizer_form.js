/**
 * Ionizer Data Entry Form Logic
 * WHY: Handles form interactions, validation, and API communication
 */

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    loadIonizers();
    setDefaultDate();
    setupEventListeners();
    checkURLParameters();
});

/**
 * Load all registered ionizers into dropdown
 * WHY: Allows user to select existing ionizer
 */
async function loadIonizers() {
    try {
        const response = await fetch('/api/ionizer/list');
        const data = await response.json();
        
        if (data.success) {
            const select = document.getElementById('ionizer-id');
            
            // Clear existing options except first
            select.innerHTML = '<option value="">Select or create new...</option>';
            
            // Add ionizers to dropdown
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
        showAlert('Error loading ionizer list', 'danger');
    }
}

/**
 * Set default measurement date to today
 * WHY: Convenience - most measurements are recorded same day
 */
function setDefaultDate() {
    const today = new Date().toISOString().split('T')[0];
    document.getElementById('measurement-date').value = today;
}

/**
 * Check URL parameters and pre-fill form
 * WHY: User comes from checklist page with frequency pre-selected
 */
function checkURLParameters() {
    const urlParams = new URLSearchParams(window.location.search);
    const frequency = urlParams.get('frequency');
    
    if (frequency) {
        document.getElementById('frequency').value = frequency;
    }
}

/**
 * Setup all event listeners
 */
function setupEventListeners() {
    // Ionizer selection change - load recent measurements
    document.getElementById('ionizer-id').addEventListener('change', function() {
        const ionizerId = this.value;
        if (ionizerId) {
            loadRecentMeasurements(ionizerId);
        } else {
            document.getElementById('recent-measurements').innerHTML = 
                '<p class="text-muted">Select an ionizer to view recent measurements</p>';
        }
    });
    
    // New ionizer button
    document.getElementById('new-ionizer-btn').addEventListener('click', function() {
        const modal = new bootstrap.Modal(document.getElementById('new-ionizer-modal'));
        modal.show();
    });
    
    // Save new ionizer
    document.getElementById('save-ionizer-btn').addEventListener('click', saveNewIonizer);
    
    // Form submission
    document.getElementById('ionizer-form').addEventListener('submit', handleFormSubmit);
    
    // Clear button
    document.getElementById('clear-btn').addEventListener('click', clearForm);
}

/**
 * Load recent measurements for selected ionizer
 * WHY: Shows context and prevents duplicate entries
 */
async function loadRecentMeasurements(ionizerId) {
    try {
        const frequency = document.getElementById('frequency').value;
        const url = `/api/ionizer/measurements/${ionizerId}?frequency=${frequency}`;
        
        const response = await fetch(url);
        const data = await response.json();
        
        const container = document.getElementById('recent-measurements');
        
        if (data.success && data.measurements.length > 0) {
            // Show last 5 measurements
            const recentMeasurements = data.measurements.slice(0, 5);
            
            let html = '<div class="list-group list-group-flush">';
            
            recentMeasurements.forEach(m => {
                html += `
                    <div class="measurement-item">
                        <strong>${m.measurement_date}</strong> - ${m.frequency}<br>
                        <small class="text-muted">
                            Decay: +${m.decay_positive}s / -${m.decay_negative}s |
                            Balance: +${m.balance_positive}V / -${m.balance_negative}V
                        </small>
                    </div>
                `;
            });
            
            html += '</div>';
            
            if (data.measurements.length > 5) {
                html += `<p class="text-muted mt-2 mb-0"><small>Showing 5 of ${data.count} measurements</small></p>`;
            }
            
            container.innerHTML = html;
        } else {
            container.innerHTML = '<p class="text-muted">No measurements found for this ionizer</p>';
        }
    } catch (error) {
        console.error('Error loading measurements:', error);
    }
}

/**
 * Save new ionizer registration
 */
async function saveNewIonizer() {
    const ionizerId = document.getElementById('new-ionizer-id').value.trim();
    const location = document.getElementById('new-ionizer-location').value.trim();
    const model = document.getElementById('new-ionizer-model').value.trim();
    
    if (!ionizerId) {
        alert('Ionizer ID is required');
        return;
    }
    
    try {
        const response = await fetch('/api/ionizer/register', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                ionizer_id: ionizerId,
                location: location || null,
                model: model || null
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            // Close modal
            const modal = bootstrap.Modal.getInstance(document.getElementById('new-ionizer-modal'));
            modal.hide();
            
            // Clear modal form
            document.getElementById('new-ionizer-form').reset();
            
            // Reload ionizer list
            await loadIonizers();
            
            // Select newly created ionizer
            document.getElementById('ionizer-id').value = ionizerId;
            loadRecentMeasurements(ionizerId);
            
            showAlert(data.message, 'success');
        } else {
            alert(data.message);
        }
    } catch (error) {
        console.error('Error registering ionizer:', error);
        alert('Error registering ionizer. Please try again.');
    }
}

/**
 * Handle form submission
 * WHY: Validates and submits measurement data to API
 */
async function handleFormSubmit(e) {
    e.preventDefault();
    
    // Collect form data
    const formData = {
        ionizer_id: document.getElementById('ionizer-id').value,
        measurement_date: document.getElementById('measurement-date').value,
        frequency: document.getElementById('frequency').value,
        decay_positive: parseFloat(document.getElementById('decay-positive').value),
        decay_negative: parseFloat(document.getElementById('decay-negative').value),
        balance_positive: parseFloat(document.getElementById('balance-positive').value),
        balance_negative: parseFloat(document.getElementById('balance-negative').value)
    };
    
    // Basic client-side validation
    if (!formData.ionizer_id) {
        showAlert('Please select or create an ionizer', 'warning');
        return;
    }
    
    if (!formData.measurement_date) {
        showAlert('Please select a measurement date', 'warning');
        return;
    }
    
    // Check for negative decay times
    if (formData.decay_positive < 0 || formData.decay_negative < 0) {
        showAlert('Decay times cannot be negative', 'warning');
        return;
    }
    
    try {
        const response = await fetch('/api/ionizer/measurement', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(formData)
        });
        
        const data = await response.json();
        
        if (data.success) {
            showAlert(data.message, 'success');
            
            // Clear measurement fields but keep ionizer selected
            document.getElementById('decay-positive').value = '';
            document.getElementById('decay-negative').value = '';
            document.getElementById('balance-positive').value = '';
            document.getElementById('balance-negative').value = '';
            
            // Reload recent measurements
            loadRecentMeasurements(formData.ionizer_id);
            
            // Set date to today for next entry
            setDefaultDate();
        } else {
            showAlert(data.message, 'danger');
        }
    } catch (error) {
        console.error('Error saving measurement:', error);
        showAlert('Error saving measurement. Please try again.', 'danger');
    }
}

/**
 * Clear all form fields
 */
function clearForm() {
    document.getElementById('ionizer-form').reset();
    setDefaultDate();
    document.getElementById('recent-measurements').innerHTML = 
        '<p class="text-muted">Select an ionizer to view recent measurements</p>';
}

/**
 * Show alert message
 * WHY: Provides user feedback for actions
 */
function showAlert(message, type) {
    const alertContainer = document.getElementById('alert-container');
    
    const alert = document.createElement('div');
    alert.className = `alert alert-${type} alert-dismissible fade show`;
    alert.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    alertContainer.innerHTML = '';
    alertContainer.appendChild(alert);
    
    // Auto-dismiss after 5 seconds
    setTimeout(() => {
        alert.remove();
    }, 5000);
    
    // Scroll to alert
    alertContainer.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

/**
 * WHY this file structure:
 * - Modular functions: Each function has single responsibility
 * - Async/await: Modern JavaScript for cleaner API calls
 * - Error handling: Try-catch blocks prevent crashes
 * - User feedback: Alerts and visual updates keep user informed
 * - Data validation: Client-side checks before server submission
 * - Progressive enhancement: Works step-by-step (load list, select, view recent, submit)
 */