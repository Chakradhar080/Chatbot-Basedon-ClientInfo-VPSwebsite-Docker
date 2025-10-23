// Chatbot functionality for VPS Management System
// This script handles all chat interactions with the backend

// API base URL - adjust to match your backend server
const CHATBOT_API_BASE_URL = 'http://127.0.0.1:8000'; // Backend runs on port 8000 according to start_servers.py

/**
 * Initialize chatbot functionality
 */
function initializeChatbot() {
    console.log('Initializing chatbot functionality...');
    
    // Add event listener for chat form submission
    const chatForm = document.getElementById('chatForm');
    const chatInput = document.getElementById('chatInput');
    
    if (chatForm && chatInput) {
        chatForm.addEventListener('submit', async function(e) {
            e.preventDefault();
            console.log('Chat form submitted');
            
            const message = chatInput.value.trim();
            if (!message) {
                console.log('Empty message, ignoring');
                return;
            }
            
            // Add user message to chat
            addMessageToChat(message, 'user');
            
            // Clear input and disable form
            chatInput.value = '';
            chatInput.disabled = true;
            
            // Show loading indicator
            const loadingMessage = addLoadingMessage();
            
            try {
                console.log('Sending message to backend:', message);
                
                // Send message to backend
                const response = await fetch(`${CHATBOT_API_BASE_URL}/query`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        query: message
                    })
                });
                
                console.log('Backend response status:', response.status);
                
                // Remove loading message
                if (loadingMessage && loadingMessage.parentNode) {
                    loadingMessage.parentNode.removeChild(loadingMessage);
                }
                
                if (response.ok) {
                    const data = await response.json();
                    console.log('Received response from backend:', data);
                    
                    // Add bot response to chat
                    addMessageToChat(data.answer, 'bot');
                } else {
                    const errorData = await response.json().catch(() => ({}));
                    console.error('Backend error response:', errorData);
                    addErrorMessage(`Sorry, I encountered an error: ${errorData.detail || 'Unknown error'}`);
                }
            } catch (error) {
                console.error('Chat error:', error);
                
                // Remove loading message
                if (loadingMessage && loadingMessage.parentNode) {
                    loadingMessage.parentNode.removeChild(loadingMessage);
                }
                
                addErrorMessage('Sorry, I\'m having trouble connecting to the server. Please try again.');
            } finally {
                // Re-enable input
                chatInput.disabled = false;
                chatInput.focus();
            }
        });
    } else {
        console.error('Chat form or input not found');
    }
    
    console.log('Chatbot functionality initialized');
}

/**
 * Add message to chat
 * @param {string} content - Message content
 * @param {string} sender - Sender type ('user' or 'bot')
 */
function addMessageToChat(content, sender) {
    const chatMessages = document.getElementById('chatMessages');
    if (!chatMessages) {
        console.error('Chat messages container not found');
        return;
    }
    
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

/**
 * Add loading message
 * @returns {HTMLElement} Loading message element
 */
function addLoadingMessage() {
    const chatMessages = document.getElementById('chatMessages');
    if (!chatMessages) {
        console.error('Chat messages container not found');
        return null;
    }
    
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

/**
 * Add error message
 * @param {string} message - Error message content
 */
function addErrorMessage(message) {
    const chatMessages = document.getElementById('chatMessages');
    if (!chatMessages) {
        console.error('Chat messages container not found');
        return;
    }
    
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

// Initialize chatbot when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    console.log('DOM loaded, initializing chatbot');
    initializeChatbot();
});

// Export functions for global access
window.initializeChatbot = initializeChatbot;
window.addMessageToChat = addMessageToChat;
window.addLoadingMessage = addLoadingMessage;
window.addErrorMessage = addErrorMessage;