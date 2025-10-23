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

// Logout functionality - with detailed debugging
function logout() {
    console.log('Logout function started');
    
    // Remove authentication tokens from both storage types
    sessionStorage.removeItem('token');
    sessionStorage.removeItem('username');
    localStorage.removeItem('token');
    localStorage.removeItem('username');
    console.log('Tokens removed');
    
    // Clear personalized elements
    const userNameEl = document.getElementById('userName');
    const dashboardUserNameEl = document.getElementById('dashboardUserName');
    const profileNameEl = document.getElementById('profileName');
    const profileEmailEl = document.getElementById('profileEmail');
    const fullNameEl = document.getElementById('fullName');
    const emailEl = document.getElementById('email');
    
    if (userNameEl) userNameEl.textContent = 'User';
    if (dashboardUserNameEl) dashboardUserNameEl.textContent = 'User';
    if (profileNameEl) profileNameEl.textContent = 'Loading...';
    if (profileEmailEl) profileEmailEl.textContent = 'Loading...';
    if (fullNameEl) fullNameEl.value = '';
    if (emailEl) emailEl.value = '';
    
    document.title = 'Dashboard - VPS Cloud';
    console.log('UI elements updated');
    
    // Force redirect to index.html
    console.log('Redirecting to index.html');
    window.location.href = 'index.html';
}

// Load user profile
async function loadUserProfile() {
    const token = await checkLoginStatus();
    if (!token) return; // Exit if not authenticated
    
    try {
        console.log('Fetching user profile with token:', token ? token.substring(0, 10) + '...' : 'No token');
        
        const response = await fetch(`${API_BASE_URL}/me`, {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        console.log('Profile response status:', response.status);
        
        if (response.ok) {
            const userData = await response.json();
            console.log('Loaded user data:', userData);
            
            // Extract username from the user object returned by the backend
            // The backend /me endpoint returns id, username, and email (based on schemas.py)
            const username = userData.username || 'User';
            const email = userData.email || 'No email';
            
            console.log(`Setting username to: ${username}, email: ${email}`);
            
            // Update profile information with the loaded data
            const userNameEl = document.getElementById('userName');
            const dashboardUserNameEl = document.getElementById('dashboardUserName');
            
            if (userNameEl) {
                userNameEl.textContent = username;
                console.log(`Updated #userName to: ${username}`);
            } else {
                console.error('Element #userName not found');
            }
            
            if (dashboardUserNameEl) {
                dashboardUserNameEl.textContent = username;
                console.log(`Updated #dashboardUserName to: ${username}`);
            } else {
                console.error('Element #dashboardUserName not found');
            }
            
            // Only update profile elements if they exist (in case there's a profile section added later)
            const profileNameEl = document.getElementById('profileName');
            const profileEmailEl = document.getElementById('profileEmail');
            if (profileNameEl) profileNameEl.textContent = username;
            if (profileEmailEl) profileEmailEl.textContent = email;
            
            // Only update form fields if they exist (in case there's a profile form added later)
            const fullNameEl = document.getElementById('fullName');
            const emailEl = document.getElementById('email');
            const accountCreatedEl = document.getElementById('accountCreated');
            if (fullNameEl) fullNameEl.value = username;
            if (emailEl) emailEl.value = email;
            if (accountCreatedEl) accountCreatedEl.value = userData.created_at || userData.created_at_iso || 'N/A';
            
            // Personalize the dashboard header
            document.title = `${username}'s VPS Dashboard`;
        } else {
            console.error('Failed to load user profile');
            const errorText = await response.text().catch(() => 'Unknown error');
            console.error('Error response text:', errorText);
            
            // Use fallback values from localStorage
            const fallbackUsername = localStorage.getItem('username') || 'User';
            console.error(`Using fallback username: ${fallbackUsername}`);
            updateProfileUI(fallbackUsername, 'Unable to load profile');
        }
    } catch (error) {
        console.error('Error loading user profile:', error);
        
        // Use fallback values from localStorage
        const fallbackUsername = localStorage.getItem('username') || 'User';
        console.error(`Using fallback username due to error: ${fallbackUsername}`);
        updateProfileUI(fallbackUsername, 'Network error');
    }
}

// Helper function to update profile UI elements
function updateProfileUI(username, email) {
    // Update elements that definitely exist in dashboard.html
    document.getElementById('userName').textContent = username;
    document.getElementById('dashboardUserName').textContent = username;
    
    // Only update other elements if they exist
    const profileNameEl = document.getElementById('profileName');
    const profileEmailEl = document.getElementById('profileEmail');
    const fullNameEl = document.getElementById('fullName');
    const emailEl = document.getElementById('email');
    
    if (profileNameEl) profileNameEl.textContent = username;
    if (profileEmailEl) profileEmailEl.textContent = email;
    if (fullNameEl) fullNameEl.value = username;
    if (emailEl) emailEl.value = email;
}

// Load VPS instances
async function loadVpsInstances() {
    const token = await checkLoginStatus();
    if (!token) return; // Exit if not authenticated
    
    try {
        const response = await fetch(`${API_BASE_URL}/vps/instances`, {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        if (response.ok) {
            const instances = await response.json();
            displayVpsInstances(instances);
        } else {
            console.error('Failed to load VPS instances:', response.status);
            // Show an empty array to update stats to 0
            displayVpsInstances([]);
        }
    } catch (error) {
        console.error('Error loading VPS instances:', error);
        // Show an empty array to update stats to 0
        displayVpsInstances([]);
    }
}

// Display VPS instances in the table
function displayVpsInstances(instances) {
    const tableBody = document.getElementById('instancesTableBody');
    const noInstancesDiv = document.getElementById('noInstances');
    
    // Update statistics
    updateStats(instances);
    
    if (instances.length === 0) {
        tableBody.style.display = 'none';
        noInstancesDiv.style.display = 'block';
        return;
    }
    
    tableBody.innerHTML = '';
    noInstancesDiv.style.display = 'none';
    
    instances.forEach(instance => {
        const row = document.createElement('tr');
        
        // Format status with badge
        let statusBadge = '<span class="badge badge-running">Running</span>';
        if (instance.status === 'stopped') {
            statusBadge = '<span class="badge badge-stopped">Stopped</span>';
        } else if (instance.status === 'pending') {
            statusBadge = '<span class="badge badge-pending">Pending</span>';
        }
        
        // Format resources display
        const resources = instance.resources || {
            cpu: '1 vCPU',
            ram: '2GB',
            storage: '30GB SSD',
            bandwidth: '1TB'
        };
        
        row.innerHTML = `
            <td>${instance.name}</td>
            <td>${instance.ip_address || 'N/A'}</td>
            <td>${statusBadge}</td>
            <td>${instance.plan || 'N/A'}</td>
            <td>
                <small>
                    <div><i class="fas fa-microchip text-primary me-1"></i> ${resources.cpu || 'N/A'}</div>
                    <div><i class="fas fa-memory text-primary me-1"></i> ${resources.ram || 'N/A'}</div>
                    <div><i class="fas fa-hdd text-primary me-1"></i> ${resources.storage || 'N/A'}</div>
                </small>
            </td>
            <td>${new Date(instance.created_at).toLocaleDateString()}</td>
            <td>
                <div class="dropdown">
                    <button class="btn btn-sm btn-outline-secondary dropdown-toggle" type="button" data-bs-toggle="dropdown">
                        Actions
                    </button>
                    <ul class="dropdown-menu">
                        <li><a class="dropdown-item" href="#" onclick="manageInstance('${instance.id}', 'start'); event.preventDefault();"><i class="fas fa-play text-success me-1"></i> Start</a></li>
                        <li><a class="dropdown-item" href="#" onclick="manageInstance('${instance.id}', 'stop'); event.preventDefault();"><i class="fas fa-stop text-warning me-1"></i> Stop</a></li>
                        <li><a class="dropdown-item" href="#" onclick="manageInstance('${instance.id}', 'restart'); event.preventDefault();"><i class="fas fa-sync text-info me-1"></i> Restart</a></li>
                        <li><hr class="dropdown-divider"></li>
                        <li><a class="dropdown-item text-danger" href="#" onclick="deleteInstance('${instance.id}'); event.preventDefault();"><i class="fas fa-trash me-1"></i> Delete</a></li>
                    </ul>
                </div>
            </td>
        `;
        
        tableBody.appendChild(row);
    });
}

// Update statistics based on instances
function updateStats(instances) {
    const total = instances.length;
    const running = instances.filter(instance => instance.status === 'running').length;
    const stopped = instances.filter(instance => instance.status === 'stopped').length;
    const pending = instances.filter(instance => instance.status === 'pending').length;
    
    document.getElementById('totalInstances').textContent = total;
    document.getElementById('runningInstances').textContent = running;
    document.getElementById('stoppedInstances').textContent = stopped;
    document.getElementById('pendingInstances').textContent = pending;
}

// Manage instance (start/stop/restart)
async function manageInstance(instanceId, action) {
    const token = await checkLoginStatus();
    if (!token) return; // Exit if not authenticated
    
    try {
        const response = await fetch(`${API_BASE_URL}/vps/instances/${instanceId}/${action}`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${token}`,
                'Content-Type': 'application/json'
            }
        });
        
        if (response.ok) {
            alert(`Instance ${action} command sent successfully!`);
            // Refresh the instances list
            loadVpsInstances();
        } else {
            alert(`Failed to ${action} the instance.`);
        }
    } catch (error) {
        console.error(`Error ${action}ing instance:`, error);
        alert(`An error occurred while trying to ${action} the instance.`);
    }
}

// Delete instance
async function deleteInstance(instanceId) {
    if (!confirm('Are you sure you want to delete this VPS instance? This action cannot be undone.')) {
        return;
    }
    
    const token = await checkLoginStatus();
    if (!token) return; // Exit if not authenticated
    
    try {
        const response = await fetch(`${API_BASE_URL}/vps/instances/${instanceId}`, {
            method: 'DELETE',
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        if (response.ok) {
            alert('Instance deleted successfully!');
            // Refresh the instances list
            loadVpsInstances();
        } else {
            alert('Failed to delete the instance.');
        }
    } catch (error) {
        console.error('Error deleting instance:', error);
        alert('An error occurred while deleting the instance.');
    }
}

// Create new instance
async function createInstance(name, plan, os, region = 'us-east', sshKey = '') {
    const token = checkLoginStatus();
    
    // Instead of creating the instance immediately, store data and redirect to payment
    const instanceData = {
        name: name,
        plan: plan,
        os: os,
        region: region,
        sshKey: sshKey
    };
    
    // Store instance data in localStorage for the payment page
    localStorage.setItem('pendingInstance', JSON.stringify(instanceData));
    
    // Close modal
    const modal = bootstrap.Modal.getInstance(document.getElementById('createInstanceModal'));
    modal.hide();
    
    // Reset form
    document.getElementById('createInstanceForm').reset();
    // Clear selected plan UI
    document.querySelectorAll('.plan-option').forEach(el => {
        el.classList.remove('border-primary', 'border-2');
    });
    
    // Redirect to payment page
    window.location.href = 'payment.html';
}

// Purchase plan
async function purchasePlan(planType) {
    const token = await checkLoginStatus();
    if (!token) return; // Exit if not authenticated
    
    if (!confirm(`Are you sure you want to purchase the ${planType} plan?`)) {
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE_URL}/vps/plans/purchase`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${token}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                plan_type: planType
            })
        });
        
        if (response.ok) {
            alert('Plan purchased successfully!');
        } else {
            alert('Failed to purchase the plan.');
        }
    } catch (error) {
        console.error('Error purchasing plan:', error);
        alert('An error occurred while purchasing the plan.');
    }
}

// Chatbot functionality
function initializeChatbot() {
    // Add event listener for chatbot toggle button
    const chatbotToggle = document.getElementById('chatbotToggle');
    const chatForm = document.getElementById('chatForm');
    const chatInput = document.getElementById('chatInput');
    const chatMessages = document.getElementById('chatMessages');
    
    if (chatbotToggle) {
        // Toggle chatbot modal
        chatbotToggle.addEventListener('click', function() {
            const chatbotModalElement = document.getElementById('chatbotModal');
            const chatbotModal = bootstrap.Modal.getInstance(chatbotModalElement) || new bootstrap.Modal(chatbotModalElement);
            
            // Toggle: if modal is already shown, hide it; otherwise show it
            if (chatbotModalElement.classList.contains('show')) {
                chatbotModal.hide();
            } else {
                chatbotModal.show();
            }
        });
    }
    
    if (chatForm && chatInput && chatMessages) {
        chatForm.addEventListener('submit', async function(e) {
            e.preventDefault();
            
            const message = chatInput.value.trim();
            if (!message) return;
            
            // Add user message to chat
            addMessageToChat(message, 'user');
            
            // Clear input and disable form
            chatInput.value = '';
            chatInput.disabled = true;
            
            // Show loading indicator
            const loadingMessage = addLoadingMessage();
            
            try {
                // Send message to backend
                const response = await fetch(`${API_BASE_URL}/query`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        query: message
                    })
                });
                
                // Remove loading message
                if (loadingMessage && loadingMessage.parentNode) {
                    loadingMessage.parentNode.removeChild(loadingMessage);
                }
                
                if (response.ok) {
                    const data = await response.json();
                    addMessageToChat(data.answer, 'bot');
                } else {
                    const errorData = await response.json().catch(() => ({}));
                    addErrorMessage(`Sorry, I encountered an error: ${errorData.detail || 'Unknown error'}`);
                }
            } catch (error) {
                // Remove loading message
                if (loadingMessage && loadingMessage.parentNode) {
                    loadingMessage.parentNode.removeChild(loadingMessage);
                }
                
                console.error('Chat error:', error);
                addErrorMessage('Sorry, I\'m having trouble connecting to the server. Please try again.');
            } finally {
                // Re-enable input
                chatInput.disabled = false;
                chatInput.focus();
            }
        });
    }
}

// Add message to chat
function addMessageToChat(content, sender) {
    const chatMessages = document.getElementById('chatMessages');
    if (!chatMessages) return;
    
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${sender}-message`;
    
    if (sender === 'user') {
        messageDiv.innerHTML = `
            <div class="message-header">
                <i class="fas fa-user me-1"></i> You
            </div>
            <div class="message-content">${content}</div>
        `;
    } else {
        messageDiv.innerHTML = `
            <div class="message-header">
                <i class="fas fa-robot me-1"></i> Support Agent
            </div>
            <div class="message-content">${content}</div>
        `;
    }
    
    chatMessages.appendChild(messageDiv);
    
    // Scroll to bottom
    chatMessages.scrollTop = chatMessages.scrollHeight;
    
    return messageDiv;
}

// Add loading message
function addLoadingMessage() {
    const chatMessages = document.getElementById('chatMessages');
    if (!chatMessages) return null;
    
    const loadingDiv = document.createElement('div');
    loadingDiv.className = 'message bot-message';
    loadingDiv.innerHTML = `
        <div class="message-header">
            <i class="fas fa-robot me-1"></i> Support Agent
        </div>
        <div class="message-content">
            <div class="chat-loading"></div>Thinking...
        </div>
    `;
    
    chatMessages.appendChild(loadingDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
    
    return loadingDiv;
}

// Add error message
function addErrorMessage(message) {
    const chatMessages = document.getElementById('chatMessages');
    if (!chatMessages) return;
    
    const errorDiv = document.createElement('div');
    errorDiv.className = 'message bot-message';
    errorDiv.innerHTML = `
        <div class="message-header text-danger">
            <i class="fas fa-exclamation-triangle me-1"></i> Error
        </div>
        <div class="message-content text-danger">${message}</div>
    `;
    
    chatMessages.appendChild(errorDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

// DOM Content Loaded
document.addEventListener('DOMContentLoaded', async function() {
    // Check login status first
    const token = await checkLoginStatus();
    if (!token) {
        return; // Stop execution if not authenticated
    }
    
    // Add history push state to handle back button
    history.pushState(null, null, window.location.href);
    window.addEventListener('popstate', function() {
        history.pushState(null, null, window.location.href);
    });
    
    // Load user profile first to ensure user info is available
    await loadUserProfile();
    
    // Load VPS instances
    loadVpsInstances();
    
    // Initialize chatbot functionality
    initializeChatbot();
    
    // Attach logout event
    document.getElementById('logoutLink')?.addEventListener('click', function(e) {
        e.preventDefault();
        console.log('Logout link clicked');
        logout();
    });
    
    // Attach edit profile event
    document.getElementById('editProfileBtn')?.addEventListener('click', function() {
        alert('Profile editing functionality would be implemented here.');
        // In a real implementation, you would enable editing for profile fields
    });
    
    // Handle create instance form submission
    const createInstanceForm = document.getElementById('createInstanceForm');
    if (createInstanceForm) {
        createInstanceForm.addEventListener('submit', function(e) {
            e.preventDefault();
            
            const name = document.getElementById('instanceName').value;
            const plan = document.getElementById('instancePlan').value;
            const region = document.getElementById('instanceRegion').value;
            const os = document.querySelector('input[name="os"]:checked').value;
            const sshKey = document.getElementById('instanceSSHKey').value;
            
            if (!name || !plan || !region || !os) {
                alert('Please fill in all required fields.');
                return;
            }
            
            createInstance(name, plan, os, region, sshKey);
        });
    }
    
    // Handle plan selection UI
    document.querySelectorAll('.plan-option').forEach(option => {
        option.addEventListener('click', function() {
            // Remove selection from all options
            document.querySelectorAll('.plan-option').forEach(el => {
                el.classList.remove('border-primary', 'border-2');
            });
            // Add selection to clicked option
            this.classList.add('border-primary', 'border-2');
            // Set the hidden input value
            document.getElementById('instancePlan').value = this.dataset.plan;
        });
    });
    
    // Smooth scrolling for navigation
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            
            const targetId = this.getAttribute('href');
            const targetElement = document.querySelector(targetId);
            
            if (targetElement) {
                window.scrollTo({
                    top: targetElement.offsetTop - 70,
                    behavior: 'smooth'
                });
            }
        });
    });
});

// Function to update navigation based on scroll position
window.addEventListener('scroll', function() {
    const sections = document.querySelectorAll('section');
    const navLinks = document.querySelectorAll('.navbar-nav .nav-link');
    
    let current = '';
    
    sections.forEach(section => {
        const sectionTop = section.offsetTop;
        const sectionHeight = section.clientHeight;
        
        if (pageYOffset >= (sectionTop - 200)) {
            current = section.getAttribute('id');
        }
    });
    
    navLinks.forEach(link => {
        link.classList.remove('active');
        if (link.getAttribute('href') === `#${current}`) {
            link.classList.add('active');
        }
    });
});