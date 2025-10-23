// API base URL - adjust to match your backend server
const API_BASE_URL = 'http://127.0.0.1:8000'; // Backend runs on port 8000 according to start_servers.py

// Check if user is already logged in by validating token
async function checkAlreadyLoggedIn() {
    // Check sessionStorage first, then localStorage
    let token = sessionStorage.getItem('token');
    let username = sessionStorage.getItem('username');
    
    // If no token in sessionStorage, check localStorage (for "remember me" users)
    if (!token) {
        token = localStorage.getItem('token');
        username = localStorage.getItem('username');
    }
    
    console.log('Checking for existing token on index page:', !!token);
    
    if (!token) {
        return false; // No token, show login form
    }
    
    // Try to validate the token by making a simple request
    try {
        const response = await fetch(`${API_BASE_URL}/me`, {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        if (response.ok) {
            // Token is valid, redirect to dashboard
            // Store in sessionStorage to ensure it's available for this session
            sessionStorage.setItem('token', token);
            sessionStorage.setItem('username', username);
            console.log('Valid token found, redirecting to dashboard...');
            window.location.href = 'dashboard.html';
            return true;
        } else {
            // Token is invalid/expired, remove it and show login form
            console.log('Invalid token found, removing and showing login form...');
            sessionStorage.removeItem('token');
            sessionStorage.removeItem('username');
            localStorage.removeItem('token');
            localStorage.removeItem('username');
            return false;
        }
    } catch (error) {
        // Network error or other issue, remove token and show login form
        console.error('Error validating token:', error);
        sessionStorage.removeItem('token');
        sessionStorage.removeItem('username');
        localStorage.removeItem('token');
        localStorage.removeItem('username');
        return false;
    }
}

// Login functionality
document.addEventListener('DOMContentLoaded', async function() {
    // Only redirect if we discover there's already a valid token
    // This happens when user refreshes dashboard or comes back later
    const isLoggedIn = await checkAlreadyLoggedIn();
    if (isLoggedIn) {
        return; // Exit early if already logged in
    }
    
    console.log('No valid token found, showing login form');
    
    // Add history state to help with navigation
    history.replaceState && history.replaceState(null, null, window.location.href);
    
    // Handle login form submission
    const loginForm = document.getElementById('loginForm');
    if (loginForm) {
        loginForm.addEventListener('submit', async function(e) {
            e.preventDefault();
            
            const username = document.getElementById('loginUsername').value;
            const password = document.getElementById('loginPassword').value;
            
            try {
                console.log('Attempting login with:', username);
                console.log('API URL:', `${API_BASE_URL}/token`);
                
                const formData = new URLSearchParams();
                formData.append('username', username);
                formData.append('password', password);
                
                console.log('Sending request with form data:', formData.toString());
                
                const response = await fetch(`${API_BASE_URL}/token`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/x-www-form-urlencoded',
                    },
                    body: formData
                });
                
                console.log('Response status:', response.status);
                
                if (response.ok) {
                    try {
                        // Try to parse JSON response
                        const data = await response.json();
                        console.log('Login successful, received data:', data);
                        
                        // Check if data has the expected format
                        if (data && data.access_token) {
                            console.log('Login successful, received token:', data.access_token);
                            sessionStorage.setItem('token', data.access_token);
                            sessionStorage.setItem('username', username);
                            // Also store in localStorage if user chose "Remember me"
                            const rememberMe = document.getElementById('rememberMe');
                            if (rememberMe && rememberMe.checked) {
                                localStorage.setItem('token', data.access_token);
                                localStorage.setItem('username', username);
                            }
                            console.log('Redirecting to dashboard...');
                            
                            // Redirect to dashboard
                            window.location.href = 'dashboard.html';
                        } else {
                            console.error('Login successful but unexpected response format:', data);
                            alert('Login response format error. Please check console.');
                        }
                    } catch (jsonError) {
                        console.error('Could not parse JSON response:', jsonError);
                        const responseText = await response.text();
                        console.log('Raw response:', responseText);
                        alert('Invalid response format from server');
                    }
                } else {
                    // For error responses
                    try {
                        const errorData = await response.json();
                        console.error('Login failed:', errorData);
                        alert(`Login failed. ${errorData.detail || 'Please check your credentials.'}`);
                    } catch (jsonError) {
                        // If error response is not JSON, try text
                        const errorText = await response.text().catch(() => 'Unknown error');
                        console.error('Login failed - response text:', errorText);
                        alert(`Login failed. ${errorText || 'Please check your credentials.'}`);
                    }
                }
            } catch (error) {
                console.error('Login error:', error);
                console.error('Error details:', error.message, error.stack);
                alert(`An error occurred during login: ${error.message || 'Please try again.'}`);
            }
        });
    }

    // Handle registration form submission
    const registerForm = document.getElementById('registerForm');
    if (registerForm) {
        registerForm.addEventListener('submit', async function(e) {
            e.preventDefault();
            
            const username = document.getElementById('registerUsername').value;
            const email = document.getElementById('registerEmail').value;
            const password = document.getElementById('registerPassword').value;
            const confirmPassword = document.getElementById('registerConfirmPassword').value;
            const selectedPlan = document.querySelector('input[name="initialPlan"]:checked')?.value || null;
            
            if (password !== confirmPassword) {
                alert('Passwords do not match!');
                return;
            }
            
            if (password.length < 6) {
                alert('Password must be at least 6 characters long!');
                return;
            }
            
            try {
                console.log('Attempting registration with:', {username, email, plan: selectedPlan});
                
                // First, register the user
                const response = await fetch(`${API_BASE_URL}/signup`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        username: username,
                        email: email,
                        password: password
                    })
                });
                
                console.log('Registration response status:', response.status);
                
                if (response.ok) {
                    // User registered successfully
                    const userData = await response.json().catch(() => ({})); // Handle potential JSON parsing issues
                    console.log('User registered:', userData);
                    
                    let message = 'Registration successful! Please log in to continue.';
                    
                    // If a plan was selected, attempt to subscribe the user
                    if (selectedPlan) {
                        // Show a loading message
                        const submitBtn = registerForm.querySelector('button[type="submit"]');
                        const originalBtnText = submitBtn.innerHTML;
                        submitBtn.innerHTML = '<span class="spinner-border spinner-border-sm" role="status" aria-hidden="true"></span> Setting up your account...';
                        submitBtn.disabled = true;
                        
                        try {
                            // Log the user in to get a token for the subscription
                            const loginResponse = await fetch(`${API_BASE_URL}/token`, {
                                method: 'POST',
                                headers: {
                                    'Content-Type': 'application/x-www-form-urlencoded',
                                },
                                body: `username=${encodeURIComponent(username)}&password=${encodeURIComponent(password)}`
                            });
                            
                            if (loginResponse.ok) {
                                const loginData = await loginResponse.json();
                                const token = loginData.access_token;
                                
                                // Subscribe to the selected plan
                                const subscribeResponse = await fetch(`${API_BASE_URL}/vps/plans/purchase`, {
                                    method: 'POST',
                                    headers: {
                                        'Authorization': `Bearer ${token}`,
                                        'Content-Type': 'application/json'
                                    },
                                    body: JSON.stringify({
                                        plan_type: selectedPlan
                                    })
                                });
                                
                                if (subscribeResponse.ok) {
                                    message = `Registration successful! You've been subscribed to the ${selectedPlan} plan.`;
                                    console.log('Plan subscribed successfully');
                                } else {
                                    // If subscription fails, warn the user but still proceed
                                    const errorData = await subscribeResponse.json().catch(() => ({}));
                                    console.error('Plan subscription failed:', errorData);
                                    message = 'Registration successful! Please subscribe to a plan from your dashboard.';
                                }
                            } else {
                                // If login after registration fails, warn the user
                                message = 'Registration successful! Please log in and subscribe to a plan from your dashboard.';
                            }
                        } catch (subscribeError) {
                            console.error('Error during subscription:', subscribeError);
                            message = 'Registration successful! Please log in and subscribe to a plan from your dashboard.';
                        } finally {
                            // Reset button state
                            submitBtn.innerHTML = originalBtnText;
                            submitBtn.disabled = false;
                            
                            // Show the final message to the user
                            alert(message);
                        }
                    } else {
                        // Show the message if no plan was selected
                        alert(message);
                    }
                    
                    // Close modal and show login
                    const registerModal = bootstrap.Modal.getInstance(document.getElementById('registerModal'));
                    if (registerModal) {
                        registerModal.hide();
                    }
                    
                    // Show login modal
                    const loginModal = new bootstrap.Modal(document.getElementById('loginModal'));
                    if (loginModal) {
                        loginModal.show();
                    }
                } else {
                    const errorText = await response.text().catch(() => 'No error text');
                    console.error('Registration failed - Response text:', errorText);
                    
                    let errorData;
                    try {
                        // Try to parse response as JSON
                        errorData = await response.json();
                    } catch {
                        // If JSON parsing fails, create a generic error object
                        errorData = { detail: errorText || 'Registration failed' };
                    }
                    
                    alert(`Registration failed: ${errorData.detail || 'Unknown error'}`);
                }
            } catch (error) {
                console.error('Registration error:', error);
                console.error('Error details:', error.message, error.stack);
                alert(`An error occurred during registration: ${error.message || 'Please try again.'}`);
            }
        });
    }

    // Handle contact form submission
    const contactForm = document.getElementById('contactForm');
    if (contactForm) {
        contactForm.addEventListener('submit', async function(e) {
            e.preventDefault();
            
            const name = document.getElementById('name').value;
            const email = document.getElementById('email').value;
            const message = document.getElementById('message').value;
            
            // For now, just show an alert
            alert('Thank you for your message! We will get back to you soon.');
            contactForm.reset();
        });
    }
});

// Function to show login modal (used in pricing section)
function showLoginModal() {
    const loginModal = new bootstrap.Modal(document.getElementById('loginModal'));
    loginModal.show();
}

// Function to navigate to dashboard
async function goToDashboard() {
    // Check token in sessionStorage first, then localStorage
    let token = sessionStorage.getItem('token');
    let username = sessionStorage.getItem('username');
    
    if (!token) {
        token = localStorage.getItem('token');
        username = localStorage.getItem('username');
    }
    
    if (token) {
        // Validate token before redirecting
        try {
            const response = await fetch(`${API_BASE_URL}/me`, {
                headers: {
                    'Authorization': `Bearer ${token}`
                }
            });
            
            if (response.ok) {
                window.location.href = 'dashboard.html';
            } else {
                // Token is invalid, remove it and show login
                sessionStorage.removeItem('token');
                sessionStorage.removeItem('username');
                localStorage.removeItem('token');
                localStorage.removeItem('username');
                const loginModal = new bootstrap.Modal(document.getElementById('loginModal'));
                loginModal.show();
            }
        } catch (error) {
            // Network error, remove tokens and show login
            sessionStorage.removeItem('token');
            sessionStorage.removeItem('username');
            localStorage.removeItem('token');
            localStorage.removeItem('username');
            const loginModal = new bootstrap.Modal(document.getElementById('loginModal'));
            loginModal.show();
        }
    } else {
        const loginModal = new bootstrap.Modal(document.getElementById('loginModal'));
        loginModal.show();
    }
}

// Chatbot functionality
document.addEventListener('DOMContentLoaded', function() {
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
        // Handle chat form submission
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
});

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