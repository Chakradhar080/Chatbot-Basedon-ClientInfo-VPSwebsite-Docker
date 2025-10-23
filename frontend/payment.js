// API base URL - adjust to match your backend server
const API_BASE_URL = 'http://127.0.0.1:8000'; // Backend runs on port 8000 according to start_servers.py

// Check if user is logged in - first check sessionStorage, then localStorage (for "remember me" functionality)
async function checkLoginStatus() {
    let token = sessionStorage.getItem('token');
    let username = sessionStorage.getItem('username');
    
    // If no token in sessionStorage, check localStorage (for "remember me" users)
    if (!token) {
        token = localStorage.getItem('token');
        username = localStorage.getItem('username');
    }
    
    console.log('Checking login status, token exists:', !!token);
    console.log('Found username:', username);
    
    if (!token) {
        // User is not logged in, redirect to login
        console.log('No token found, redirecting to login page');
        window.location.href = 'index.html';
        return null;
    }
    
    // Try to validate the token by making a simple request
    try {
        const response = await fetch(`${API_BASE_URL}/me`, {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        if (!response.ok) {
            // Token is invalid/expired, remove it and redirect to login
            console.log('Invalid token found, removing and redirecting to login...');
            sessionStorage.removeItem('token');
            sessionStorage.removeItem('username');
            localStorage.removeItem('token');
            localStorage.removeItem('username');
            window.location.href = 'index.html';
            return null;
        }
    } catch (error) {
        console.error('Error validating token:', error);
        // Network error or other issue, remove token and redirect to login
        sessionStorage.removeItem('token');
        sessionStorage.removeItem('username');
        localStorage.removeItem('token');
        localStorage.removeItem('username');
        window.location.href = 'index.html';
        return null;
    }
    
    return token;
}

// Get instance data from localStorage
function getInstanceData() {
    const instanceData = localStorage.getItem('pendingInstance');
    if (instanceData) {
        try {
            return JSON.parse(instanceData);
        } catch (error) {
            console.error('Error parsing instance data:', error);
            return null;
        }
    }
    return null;
}

// Load order summary
function loadOrderSummary() {
    const instanceData = getInstanceData();
    if (!instanceData) {
        console.error('No instance data found, showing default values');
        // Don't redirect, just show default values
        document.getElementById('instanceNameSummary').textContent = 'N/A';
        document.getElementById('planNameSummary').textContent = 'N/A';
        document.getElementById('regionSummary').textContent = 'N/A';
        document.getElementById('totalAmount').textContent = `$0.00`;
        document.getElementById('payAmount').textContent = `$0.00`;
        return;
    }
    
    // Update summary elements
    document.getElementById('instanceNameSummary').textContent = instanceData.name || 'N/A';
    document.getElementById('planNameSummary').textContent = instanceData.plan || 'N/A';
    document.getElementById('regionSummary').textContent = instanceData.region || 'N/A';
    
    // Calculate and display total amount
    const planPrices = {
        'basic': 10,
        'professional': 25,
        'enterprise': 50
    };
    
    const total = planPrices[instanceData.plan] || 0;
    document.getElementById('totalAmount').textContent = `${total.toFixed(2)}`;
    document.getElementById('payAmount').textContent = `${total.toFixed(2)}`;
}

// Calculate total amount based on plan
function calculateTotal(plan) {
    const planPrices = {
        'basic': 10,
        'professional': 25,
        'enterprise': 50
    };
    return planPrices[plan] || 0;
}

// Process credit card payment
async function processCardPayment() {
    const token = await checkLoginStatus();
    if (!token) return;
    
    // Get form data
    const cardNumber = document.getElementById('cardNumber').value;
    const expiryDate = document.getElementById('expiryDate').value;
    const cvv = document.getElementById('cvv').value;
    const cardName = document.getElementById('cardName').value;
    const billingAddress = document.getElementById('billingAddress').value;
    const saveCard = document.getElementById('saveCard').checked;
    
    // Validate form data
    if (!cardNumber || !expiryDate || !cvv || !cardName || !billingAddress) {
        alert('Please fill in all required fields.');
        return;
    }
    
    // Simple card number validation
    if (cardNumber.replace(/\s/g, '').length < 13) {
        alert('Please enter a valid card number.');
        return;
    }
    
    // Simple expiry date validation
    if (!/^\d{2}\/\d{2}$/.test(expiryDate)) {
        alert('Please enter a valid expiry date (MM/YY).');
        return;
    }
    
    // Simple CVV validation
    if (!/^\d{3,4}$/.test(cvv)) {
        alert('Please enter a valid CVV (3 or 4 digits).');
        return;
    }
    
    try {
        // Show loading state
        const payButton = document.getElementById('payNowButton');
        const originalButtonText = payButton.innerHTML;
        payButton.innerHTML = '<span class="spinner-border spinner-border-sm me-1" role="status" aria-hidden="true"></span> Processing...';
        payButton.disabled = true;
        
        // Simulate payment processing (in a real app, this would call a payment gateway)
        await new Promise(resolve => setTimeout(resolve, 2000));
        
        // Simulate successful payment
        console.log('Payment processed successfully');
        
        // Create the instance after successful payment
        await createInstanceAfterPayment();
        
    } catch (error) {
        console.error('Payment error:', error);
        alert(`Payment failed: ${error.message || 'An error occurred during payment processing.'}`);
    } finally {
        // Restore button state
        const payButton = document.getElementById('payNowButton');
        payButton.disabled = false;
        payButton.innerHTML = originalButtonText;
    }
}

// Process PayPal payment
function processPayPalPayment() {
    alert('Redirecting to PayPal for secure payment processing...');
    // Simulate PayPal payment
    setTimeout(() => {
        createInstanceAfterPayment();
    }, 2000);
}

// Process crypto payment
function processCryptoPayment(currency) {
    alert(`Preparing ${currency} payment... You will receive wallet details shortly.`);
    // Simulate crypto payment
    setTimeout(() => {
        createInstanceAfterPayment();
    }, 2000);
}

// Create instance after successful payment
async function createInstanceAfterPayment() {
    const token = await checkLoginStatus();
    if (!token) return;
    
    try {
        // Get instance data
        const instanceData = getInstanceData();
        if (!instanceData) {
            throw new Error('No instance data found');
        }
        
        console.log('Creating instance with data:', instanceData);
        
        // Create the instance
        const response = await fetch(`${API_BASE_URL}/vps/instances/`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${token}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                name: instanceData.name,
                plan: instanceData.plan,
                os: instanceData.os,
                region: instanceData.region,
                ssh_key: instanceData.sshKey
            })
        });
        
        if (response.ok) {
            // Success - clear pending instance and redirect to dashboard
            localStorage.removeItem('pendingInstance');
            alert('Payment processed successfully! Your VPS instance is being created.');
            window.location.href = 'dashboard.html';
        } else {
            const errorData = await response.json();
            throw new Error(errorData.detail || 'Failed to create instance');
        }
    } catch (error) {
        console.error('Instance creation error:', error);
        alert('Instance creation failed: ' + (error.message || 'An error occurred while creating your instance.'));
    }
}

// Select crypto currency
function selectCrypto(currency) {
    alert(`Selected ${currency}. Generating payment details...`);
    processCryptoPayment(currency);
}

// Go back to instance creation
async function goBack() {
    // Check if user is logged in before redirecting
    const token = await checkLoginStatus();
    if (!token) {
        return; // Will redirect to login in checkLoginStatus
    }
    
    // Clear pending instance data
    localStorage.removeItem('pendingInstance');
    window.location.href = 'dashboard.html';
}

// DOM Content Loaded
document.addEventListener('DOMContentLoaded', async function() {
    // Check login status
    const token = await checkLoginStatus();
    if (!token) {
        return;
    }
    
    // Load order summary
    loadOrderSummary();
    
    // Add event listeners
    document.getElementById('payNowButton').addEventListener('click', function() {
        const activeTab = document.querySelector('.tab-pane.active').id;
        
        switch (activeTab) {
            case 'card':
                processCardPayment();
                break;
            case 'paypal':
                processPayPalPayment();
                break;
            case 'crypto':
                alert('Please select a cryptocurrency first.');
                break;
            default:
                alert('Please select a payment method.');
        }
    });
    
    document.getElementById('paypalButton').addEventListener('click', function() {
        processPayPalPayment();
    });
    
    // Add event listener to back button if it exists
    const backButtons = document.querySelectorAll('[onclick*="goBack"]');
    if (backButtons.length > 0) {
        backButtons.forEach(button => {
            // Need to reassign the onclick handler to be async
            button.addEventListener('click', async function(e) {
                e.preventDefault();
                await goBack();
            });
        });
    }
    
    // Add form validation for card number formatting
    const cardNumberInput = document.getElementById('cardNumber');
    if (cardNumberInput) {
        cardNumberInput.addEventListener('input', function(e) {
            let value = e.target.value.replace(/\s/g, '').replace(/[^0-9]/gi, '');
            let formattedValue = '';
            
            for (let i = 0; i < value.length; i++) {
                if (i > 0 && i % 4 === 0) {
                    formattedValue += ' ';
                }
                formattedValue += value[i];
            }
            
            e.target.value = formattedValue;
        });
    }
    
    // Add form validation for expiry date formatting
    const expiryDateInput = document.getElementById('expiryDate');
    if (expiryDateInput) {
        expiryDateInput.addEventListener('input', function(e) {
            let value = e.target.value.replace(/[^0-9]/g, '');
            
            if (value.length >= 2) {
                value = value.substring(0, 2) + '/' + value.substring(2, 4);
            }
            
            e.target.value = value;
        });
    }
});