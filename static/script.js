document.addEventListener('DOMContentLoaded', function() {
    const chatMessages = document.getElementById('chatMessages');
    const messageInput = document.getElementById('messageInput');
    const sendButton = document.getElementById('sendButton');
    
    let currentAction = '';
    let currentQuestion = '';
    let editIndex = null;
    
    // Add initial bot message
    addMessage('🤖 <- this bot can answer your questions! type "help" if you need anything else.', 'bot');
    
    // Send message when button is clicked
    sendButton.addEventListener('click', sendMessage);
    
    // Send message when Enter key is pressed
    messageInput.addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            sendMessage();
        }
    });
    
    function sendMessage() {
        const message = messageInput.value.trim();
        if (!message) return;
        
        // Add user message to chat
        addMessage(message, 'user');
        messageInput.value = '';
        
        // Prepare data to send to server
        const data = {
            message: message,
            action: currentAction,
            question: currentQuestion,
            edit_index: editIndex
        };
        
        // Send message to server
        fetch('/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(data)
        })
        .then(response => response.json())
        .then(data => {
            // Add bot response to chat
            addMessage(data.response, 'bot');
            
            // Update state for multi-step operations
            if (data.action) {
                currentAction = data.action;
            } else {
                currentAction = '';
            }
            
            if (data.question) {
                currentQuestion = data.question;
            }
            
            if (data.edit_index !== undefined) {
                editIndex = data.edit_index;
            }
            
            // Scroll to bottom
            chatMessages.scrollTop = chatMessages.scrollHeight;
        })
        .catch(error => {
            console.error('Error:', error);
            addMessage('🤖: Oops! Something went wrong. Please try again.', 'bot');
        });
    }
    
    function addMessage(text, sender) {
        const messageDiv = document.createElement('div');
        messageDiv.classList.add('message');
        messageDiv.classList.add(sender + '-message');
        messageDiv.textContent = text;
        
        chatMessages.appendChild(messageDiv);
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }
});