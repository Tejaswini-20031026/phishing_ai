/* 
   AI-Powered Phishing Detection System - JavaScript
   Client-side functionality and interactivity
*/

document.addEventListener('DOMContentLoaded', function() {
    // Initialize tooltips and popovers
    initializeBootstrapComponents();
    
    // Setup form handlers
    setupFormHandlers();
    
    // Animate stats on page load
    animateStatistics();
});

/**
 * Initialize Bootstrap tooltip and popover components
 */
function initializeBootstrapComponents() {
    // Tooltips
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
    
    // Popovers
    const popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    popoverTriggerList.map(function (popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });
}

/**
 * Setup form submission handlers
 */
function setupFormHandlers() {
    const urlForm = document.querySelector('form');
    if (!urlForm) return;
    
    urlForm.addEventListener('submit', function(e) {
        const urlInput = document.getElementById('urlInput');
        if (urlInput && urlInput.value.trim() === '') {
            e.preventDefault();
            showNotification('Please enter a URL', 'error');
            return false;
        }
    });
}

/**
 * Animate statistics numbers on page load
 */
function animateStatistics() {
    const stats = document.querySelectorAll('[data-stat-count]');
    stats.forEach(stat => {
        const finalValue = parseInt(stat.getAttribute('data-stat-count'));
        if (!isNaN(finalValue)) {
            animateNumber(stat, finalValue);
        }
    });
}

/**
 * Animate number counting effect
 */
function animateNumber(element, finalValue) {
    let currentValue = 0;
    const increment = Math.ceil(finalValue / 30);
    const interval = setInterval(() => {
        currentValue += increment;
        if (currentValue >= finalValue) {
            element.textContent = finalValue;
            clearInterval(interval);
        } else {
            element.textContent = currentValue;
        }
    }, 10);
}

/**
 * Show notification toast
 */
function showNotification(message, type = 'info') {
    const alertClass = `alert-${type === 'error' ? 'danger' : type}`;
    const alertHTML = `
        <div class="alert ${alertClass} alert-dismissible fade show" role="alert">
            <i class="fas fa-${type === 'error' ? 'exclamation-circle' : 'check-circle'}"></i>
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        </div>
    `;
    
    const container = document.querySelector('.container-fluid') || document.querySelector('.container');
    if (container) {
        const alertDiv = document.createElement('div');
        alertDiv.innerHTML = alertHTML;
        container.insertBefore(alertDiv.firstElementChild, container.firstChild);
    }
}

/**
 * Copy text to clipboard
 */
function copyToClipboard(text) {
    navigator.clipboard.writeText(text).then(() => {
        showNotification('URL copied to clipboard!', 'success');
    }).catch(() => {
        showNotification('Failed to copy URL', 'error');
    });
}

/**
 * Format URL for display (truncate if too long)
 */
function formatURL(url, maxLength = 60) {
    if (url.length > maxLength) {
        return url.substring(0, maxLength) + '...';
    }
    return url;
}

/**
 * Validate URL format
 */
function validateURL(url) {
    try {
        new URL(url);
        return true;
    } catch (error) {
        return false;
    }
}

/**
 * Get risk level color class
 */
function getRiskLevelClass(riskLevel) {
    switch(riskLevel.toUpperCase()) {
        case 'HIGH':
            return 'text-danger';
        case 'MEDIUM':
            return 'text-warning';
        case 'LOW':
            return 'text-success';
        default:
            return 'text-info';
    }
}

/**
 * Get prediction color class
 */
function getPredictionClass(prediction) {
    if (prediction.toLowerCase().includes('phishing')) {
        return 'text-danger';
    }
    return 'text-success';
}

/**
 * Format date to readable format
 */
function formatDate(dateString) {
    const options = { 
        year: 'numeric', 
        month: 'short', 
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    };
    return new Date(dateString).toLocaleDateString('en-US', options);
}

/**
 * Show loading spinner
 */
function showLoadingSpinner(message = 'Loading...') {
    const spinnerHTML = `
        <div class="spinner-container">
            <div class="text-center">
                <div class="spinner-border" role="status">
                    <span class="visually-hidden">Loading...</span>
                </div>
                <p class="text-light mt-3">${message}</p>
            </div>
        </div>
    `;
    document.body.innerHTML = spinnerHTML;
}

/**
 * Hide loading spinner
 */
function hideLoadingSpinner() {
    const spinner = document.querySelector('.spinner-container');
    if (spinner) {
        spinner.remove();
    }
}

/**
 * API Call helper
 */
async function apiCall(endpoint, method = 'GET', data = null) {
    try {
        const options = {
            method: method,
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCookie('csrftoken')
            }
        };
        
        if (data && method !== 'GET') {
            options.body = JSON.stringify(data);
        }
        
        const response = await fetch(endpoint, options);
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        return await response.json();
    } catch (error) {
        console.error('API Error:', error);
        showNotification('Network error occurred', 'error');
        return null;
    }
}

/**
 * Get CSRF token from cookies
 */
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

/**
 * Debounce function for search and input
 */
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

/**
 * Smooth scroll to element
 */
function smoothScroll(elementId) {
    const element = document.getElementById(elementId);
    if (element) {
        element.scrollIntoView({ behavior: 'smooth' });
    }
}

/**
 * Export data to CSV
 */
function exportToCSV(filename, tableElement) {
    let csv = [];
    const rows = tableElement.querySelectorAll("tr");
    
    for (let row of rows) {
        let csvRow = [];
        const cols = row.querySelectorAll("td, th");
        
        for (let col of cols) {
            csvRow.push(col.innerText);
        }
        csv.push(csvRow.join(","));
    }
    
    downloadCSV(csv.join("\n"), filename);
}

/**
 * Download CSV file
 */
function downloadCSV(csv, filename) {
    const csvFile = new Blob([csv], { type: "text/csv" });
    const downloadLink = document.createElement("a");
    downloadLink.href = URL.createObjectURL(csvFile);
    downloadLink.download = filename;
    document.body.appendChild(downloadLink);
    downloadLink.click();
    document.body.removeChild(downloadLink);
}

/**
 * Print document
 */
function printDocument(title = 'Report') {
    const printWindow = window.open('', '', 'height=600,width=800');
    printWindow.document.write('<html><head><title>' + title + '</title>');
    printWindow.document.write('</head><body>');
    printWindow.document.write('<h1>' + title + '</h1>');
    printWindow.document.write(document.body.innerHTML);
    printWindow.document.write('</body></html>');
    printWindow.document.close();
    printWindow.print();
}

/**
 * Dark mode toggle
 */
function toggleDarkMode() {
    document.body.classList.toggle('dark-theme');
    localStorage.setItem('darkMode', document.body.classList.contains('dark-theme'));
}

// Load dark mode preference
window.addEventListener('load', function() {
    if (localStorage.getItem('darkMode') === 'false') {
        document.body.classList.remove('dark-theme');
    }
});

/**
 * Initialize Chart.js charts with dark theme
 */
function initializeDarkCharts() {
    Chart.defaults.color = '#adb5bd';
    Chart.defaults.borderColor = 'rgba(255, 255, 255, 0.1)';
}

initializeDarkCharts();

console.log('Phishing Detection System loaded successfully!');
