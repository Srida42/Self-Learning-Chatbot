document.addEventListener('DOMContentLoaded', function() {
    const chatMessages = document.getElementById('chatMessages');
    const messageInput = document.getElementById('messageInput');
    const sendButton = document.getElementById('sendButton');
    
    // Create welcome message as separate centered text
    const welcomeMessage = document.createElement('div');
    welcomeMessage.classList.add('welcome-message');
    welcomeMessage.textContent = 'this bot can answer your questions! type "help" if you need anything else.';
    chatMessages.appendChild(welcomeMessage);
    
    sendButton.addEventListener('click', sendMessage);
    
    messageInput.addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            sendMessage();
        }
    });
    
    function sendMessage() {
        const message = messageInput.value.trim();
        if (!message) return;
        
        addMessage(message, 'user');
        messageInput.value = '';
        
        fetch('/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({message: message})
        })
        .then(response => response.json())
        .then(data => {
            addMessage(data.response, 'bot');
            chatMessages.scrollTop = chatMessages.scrollHeight;
        })
        .catch(error => {
            console.error('Error:', error);
            addMessage('Oops! Something went wrong. Please try again.', 'bot');
        });
    }
    
    function addMessage(text, sender) {
        const messageContainer = document.createElement('div');
        messageContainer.classList.add('message-container');
        messageContainer.classList.add(sender);
        
        const avatar = document.createElement('div');
        avatar.classList.add('avatar');
        avatar.classList.add(sender + '-avatar');
        avatar.textContent = sender === 'bot' ? '🤖' : '👤';
        
        const messageContent = document.createElement('div');
        messageContent.classList.add('message-content');
        messageContent.classList.add(sender + '-message');
        
        const formattedText = text.replace(/\n/g, '<br>');
        messageContent.innerHTML = formattedText;
        
        messageContainer.appendChild(avatar);
        messageContainer.appendChild(messageContent);
        
        chatMessages.appendChild(messageContainer);
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }
});