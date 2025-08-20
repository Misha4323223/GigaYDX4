// Минималистичный AI Супер Чат - JavaScript
class ChatInterface {
    constructor() {
        this.isWaitingForResponse = false;
        this.messageCount = 0;
        this.imageCount = 0;
        this.currentTheme = 'dark';
        
        // Инициализация элементов интерфейса
        this.initializeElements();
        this.initializeEventListeners();
        this.loadChatHistory();
        this.loadStatusIndicators();
        
        // ✨ НОВОЕ: Загружаем статистику адаптивного сознания
        this.loadConsciousnessStats();
        setInterval(() => this.loadConsciousnessStats(), 5000);
        this.updateStats();
        
        console.log('DOM загружен, инициализируем чат...');
    }
    
    initializeElements() {
        // Основные элементы
        this.chatForm = document.getElementById('chatForm');
        this.messageInput = document.getElementById('messageInput');
        this.messagesContainer = document.getElementById('messages');
        this.clearButton = document.getElementById('clearChat');
        this.statusIndicators = document.getElementById('statusIndicators');
        
        // Боковая панель
        this.sidebar = document.getElementById('sidebar');
        this.sidebarToggle = document.getElementById('sidebarToggle');
        this.newChatBtn = document.getElementById('newChatBtn');
        this.historySearch = document.getElementById('historySearch');
        this.chatHistoryList = document.getElementById('chatHistoryList');
        this.settingsBtn = document.getElementById('settingsBtn');
        
        // Дополнительные элементы
        this.themeToggle = document.getElementById('themeToggle');
        
        // Статистика
        this.messageCountEl = document.getElementById('messageCount');
        this.imageCountEl = document.getElementById('imageCount');
        
        // Проверка критических элементов
        if (!this.chatForm || !this.messageInput || !this.messagesContainer) {
            console.error('Критические элементы интерфейса не найдены');
            return false;
        }
        
        return true;
    }
    
    initializeEventListeners() {
        // Основные обработчики
        this.chatForm?.addEventListener('submit', (e) => {
            e.preventDefault();
            this.sendMessage();
        });
        
        this.clearButton?.addEventListener('click', () => {
            this.clearChat();
        });
        
        // Автоматическое изменение размера textarea
        this.messageInput?.addEventListener('input', () => {
            this.autoResizeTextarea();
        });
        
        // Обработчик Ctrl+Enter для отправки
        this.messageInput?.addEventListener('keydown', (e) => {
            if (e.ctrlKey && e.key === 'Enter') {
                e.preventDefault();
                this.sendMessage();
            }
        });
        
        // Боковая панель
        this.sidebarToggle?.addEventListener('click', () => {
            this.toggleSidebar();
        });
        
        this.newChatBtn?.addEventListener('click', () => {
            this.startNewChat();
        });
        
        this.settingsBtn?.addEventListener('click', () => {
            this.openSettings();
        });
        
        // Поиск по истории
        this.historySearch?.addEventListener('input', (e) => {
            this.searchHistory(e.target.value);
        });
        
        // Переключение темы
        this.themeToggle?.addEventListener('click', () => {
            this.toggleTheme();
        });
        
        // Адаптивность
        window.addEventListener('resize', () => {
            this.handleResize();
        });
    }
    
    autoResizeTextarea() {
        if (!this.messageInput) return;
        
        this.messageInput.style.height = 'auto';
        const maxHeight = 120;
        const newHeight = Math.min(this.messageInput.scrollHeight, maxHeight);
        this.messageInput.style.height = newHeight + 'px';
    }
    
    async sendMessage() {
        const message = this.messageInput?.value.trim();
        if (!message || this.isWaitingForResponse) return;
        
        // Добавляем сообщение пользователя
        this.addMessage(message, 'user');
        this.messageInput.value = '';
        this.autoResizeTextarea();
        
        // Показываем индикатор загрузки
        this.isWaitingForResponse = true;
        this.showTypingIndicator();
        this.updateStats();
        
        // ✨ НОВОЕ: Активируем индикатор сознания во время обработки
        if (window.consciousnessIndicator) {
            window.consciousnessIndicator.setActive(true);
        }
        
        try {
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ message })
            });
            
            const data = await response.json();
            
            if (data.status === 'success') {
                if (data.type === 'image' && data.image_url) {
                    // Сообщение с изображением
                    this.addImageMessage(data.response, data.image_url, data.prompt, data.service);
                    this.imageCount++;
                } else {
                    // Обычное текстовое сообщение
                    this.addMessage(data.response, 'assistant');
                }
                this.updateStats();
            } else {
                this.addMessage(`Ошибка: ${data.error}`, 'error');
            }
        } catch (error) {
            console.error('Ошибка при отправке сообщения:', error);
            this.addMessage('Произошла ошибка при отправке сообщения. Проверьте подключение к интернету.', 'error');
        } finally {
            this.hideTypingIndicator();
            this.isWaitingForResponse = false;
            
            // ✨ НОВОЕ: Деактивируем индикатор сознания после обработки
            if (window.consciousnessIndicator) {
                window.consciousnessIndicator.setActive(false);
            }
        }
    }
    
    addMessage(content, role, timestamp = null) {
        if (!this.messagesContainer) return;
        
        // Удаляем приветственное сообщение при первом сообщении
        const welcomeMessage = this.messagesContainer.querySelector('.welcome-message');
        if (welcomeMessage) {
            welcomeMessage.remove();
        }
        
        const messageDiv = document.createElement('div');
        messageDiv.classList.add('message', role);
        
        const avatar = this.createAvatar(role);
        const content_div = this.createMessageContent(content, role, timestamp);
        
        if (role === 'user') {
            messageDiv.appendChild(content_div);
            messageDiv.appendChild(avatar);
        } else {
            messageDiv.appendChild(avatar);
            messageDiv.appendChild(content_div);
        }
        
        this.messagesContainer.appendChild(messageDiv);
        this.scrollToBottom();
        
        // Обновляем счетчик сообщений
        if (role === 'user' || role === 'assistant') {
            this.messageCount++;
        }
    }
    
    createAvatar(role) {
        const avatar = document.createElement('div');
        avatar.classList.add('message-avatar');
        
        switch (role) {
            case 'user':
                avatar.textContent = 'У';
                break;
            case 'assistant':
                avatar.textContent = 'AI';
                break;
            case 'system':
                avatar.textContent = 'ℹ️';
                break;
            case 'error':
                avatar.textContent = '⚠️';
                break;
        }
        
        return avatar;
    }
    
    createMessageContent(content, role, timestamp) {
        const contentDiv = document.createElement('div');
        contentDiv.classList.add('message-content');
        
        const bubble = document.createElement('div');
        bubble.classList.add('message-bubble');
        
        const textDiv = document.createElement('div');
        textDiv.classList.add('message-text');
        
        // Обработка markdown и HTML
        textDiv.innerHTML = this.formatMessage(content);
        
        bubble.appendChild(textDiv);
        
        // Добавляем время
        if (timestamp || role === 'user' || role === 'assistant') {
            const timeDiv = document.createElement('div');
            timeDiv.classList.add('message-time');
            timeDiv.textContent = timestamp || new Date().toLocaleTimeString('ru-RU', {
                hour: '2-digit',
                minute: '2-digit'
            });
            bubble.appendChild(timeDiv);
        }
        
        contentDiv.appendChild(bubble);
        return contentDiv;
    }
    
    formatMessage(content) {
        // Простая обработка markdown
        return content
            .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
            .replace(/\*(.*?)\*/g, '<em>$1</em>')
            .replace(/\n/g, '<br>')
            .replace(/`(.*?)`/g, '<code>$1</code>');
    }
    
    addImageMessage(message, imageUrl, prompt, service) {
        if (!this.messagesContainer) return;
        
        // Удаляем приветственное сообщение
        const welcomeMessage = this.messagesContainer.querySelector('.welcome-message');
        if (welcomeMessage) {
            welcomeMessage.remove();
        }
        
        const messageDiv = document.createElement('div');
        messageDiv.classList.add('message', 'assistant');
        
        const avatar = this.createAvatar('assistant');
        const contentDiv = document.createElement('div');
        contentDiv.classList.add('message-content');
        
        const bubble = document.createElement('div');
        bubble.classList.add('message-bubble');
        
        // Текст сообщения
        const textDiv = document.createElement('div');
        textDiv.classList.add('message-text');
        textDiv.innerHTML = this.formatMessage(message);
        bubble.appendChild(textDiv);
        
        // Изображение
        const imageContainer = document.createElement('div');
        imageContainer.classList.add('message-image');
        
        const img = document.createElement('img');
        img.src = imageUrl;
        img.alt = prompt;
        img.loading = 'lazy';
        img.style.maxWidth = '100%';
        img.style.borderRadius = '12px';
        
        imageContainer.appendChild(img);
        
        // Информация об изображении
        const imageInfo = document.createElement('div');
        imageInfo.classList.add('image-info');
        imageInfo.innerHTML = `
            <strong>Промпт:</strong> ${prompt}<br>
            <strong>Сервис:</strong> ${service}
        `;
        
        imageContainer.appendChild(imageInfo);
        bubble.appendChild(imageContainer);
        
        // Время
        const timeDiv = document.createElement('div');
        timeDiv.classList.add('message-time');
        timeDiv.textContent = new Date().toLocaleTimeString('ru-RU', {
            hour: '2-digit',
            minute: '2-digit'
        });
        bubble.appendChild(timeDiv);
        
        contentDiv.appendChild(bubble);
        messageDiv.appendChild(avatar);
        messageDiv.appendChild(contentDiv);
        
        this.messagesContainer.appendChild(messageDiv);
        this.scrollToBottom();
        
        this.messageCount++;
    }
    
    showTypingIndicator() {
        if (!this.messagesContainer) return;
        
        const typingDiv = document.createElement('div');
        typingDiv.classList.add('typing-indicator');
        typingDiv.id = 'typingIndicator';
        
        const avatar = document.createElement('div');
        avatar.classList.add('typing-avatar');
        avatar.textContent = 'AI';
        
        const bubble = document.createElement('div');
        bubble.classList.add('typing-bubble');
        
        const dots = document.createElement('div');
        dots.classList.add('typing-dots');
        dots.innerHTML = '<span class="typing-dot"></span><span class="typing-dot"></span><span class="typing-dot"></span>';
        
        bubble.appendChild(dots);
        typingDiv.appendChild(avatar);
        typingDiv.appendChild(bubble);
        
        this.messagesContainer.appendChild(typingDiv);
        this.scrollToBottom();
    }
    
    hideTypingIndicator() {
        const typingIndicator = document.getElementById('typingIndicator');
        if (typingIndicator) {
            typingIndicator.remove();
        }
    }
    
    scrollToBottom() {
        if (this.messagesContainer) {
            setTimeout(() => {
                this.messagesContainer.scrollTop = this.messagesContainer.scrollHeight;
            }, 100);
        }
    }
    
    async loadChatHistory() {
        try {
            const response = await fetch('/api/history');
            const data = await response.json();
            
            if (data.history && data.history.length > 0) {
                // Удаляем приветственное сообщение
                const welcomeMessage = this.messagesContainer?.querySelector('.welcome-message');
                if (welcomeMessage) {
                    welcomeMessage.remove();
                }
                
                data.history.forEach(msg => {
                    if (msg.role === 'user') {
                        this.addMessage(msg.content, 'user');
                        this.messageCount++;
                    } else if (msg.role === 'assistant') {
                        if (msg.type === 'image' && msg.has_image) {
                            this.addMessage(msg.content, 'assistant');
                            this.imageCount++;
                        } else {
                            this.addMessage(msg.content, 'assistant');
                        }
                        this.messageCount++;
                    }
                });
                this.updateStats();
                this.scrollToBottom();
            }
        } catch (error) {
            console.error('Ошибка загрузки истории:', error);
        }
    }
    
    async loadStatusIndicators() {
        try {
            // Загружаем статус модели
            const modelResponse = await fetch('/api/model_status');
            const modelData = await modelResponse.json();
            
            // Загружаем статус изображений
            const imageResponse = await fetch('/api/image_status');
            const imageData = await imageResponse.json();
            
            // Загружаем статистику памяти
            const memoryResponse = await fetch('/api/memory/stats');
            const memoryData = await memoryResponse.json();
            
            this.renderStatusIndicators(modelData, imageData, memoryData);
        } catch (error) {
            console.error('Ошибка загрузки статусов:', error);
        }
    }
    
    renderStatusIndicators(modelData, imageData, memoryData) {
        if (!this.statusIndicators) return;
        
        this.statusIndicators.innerHTML = '';
        
        // Статус GigaChat
        const modelIndicator = this.createStatusIndicator(
            'GigaChat',
            modelData.status === 'success' ? 'success' : 'error',
            modelData.message || 'Статус неизвестен'
        );
        this.statusIndicators.appendChild(modelIndicator);
        
        // Статус Kandinsky
        const imageIndicator = this.createStatusIndicator(
            'Kandinsky',
            imageData.kandinsky?.available ? 'success' : 'error',
            imageData.kandinsky?.message || 'Статус неизвестен'
        );
        this.statusIndicators.appendChild(imageIndicator);
        
        // Статус памяти
        if (memoryData.status === 'success') {
            const memoryIndicator = this.createStatusIndicator(
                'Память',
                'success',
                `${memoryData.total_entries || 0} записей`
            );
            this.statusIndicators.appendChild(memoryIndicator);
        }
    }
    
    createStatusIndicator(label, status, message) {
        const indicator = document.createElement('div');
        indicator.classList.add('status-indicator', status);
        
        const dot = document.createElement('div');
        dot.classList.add('status-dot');
        
        const text = document.createElement('span');
        text.textContent = `${label}: ${message}`;
        
        indicator.appendChild(dot);
        indicator.appendChild(text);
        
        return indicator;
    }
    
    updateStats() {
        if (this.messageCountEl) {
            this.messageCountEl.textContent = this.messageCount;
        }
        if (this.imageCountEl) {
            this.imageCountEl.textContent = this.imageCount;
        }
    }
    
    async clearChat() {
        if (!confirm('Вы уверены, что хотите очистить историю чата?')) return;
        
        try {
            const response = await fetch('/api/clear', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                }
            });
            
            const data = await response.json();
            
            if (data.status === 'success') {
                this.messagesContainer.innerHTML = `
                    <div class="welcome-message">
                        <div class="welcome-icon">
                            <svg width="48" height="48" viewBox="0 0 48 48" fill="none">
                                <rect width="48" height="48" rx="12" fill="url(#welcomeGradient)"/>
                                <path d="M16 20l8 8 8-8" stroke="white" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                                <defs>
                                    <linearGradient id="welcomeGradient" x1="0%" y1="0%" x2="100%" y2="100%">
                                        <stop offset="0%" stop-color="#4facfe"/>
                                        <stop offset="100%" stop-color="#00f2fe"/>
                                    </linearGradient>
                                </defs>
                            </svg>
                        </div>
                        <h3>Добро пожаловать в AI Супер Чат!</h3>
                        <p>Я ваш интеллектуальный ассистент с расширенными возможностями:</p>
                        <div class="capabilities">
                            <div class="capability">
                                <div class="capability-icon brain">🧠</div>
                                <div>
                                    <h4>GigaChat</h4>
                                    <p>Умные ответы на любые вопросы</p>
                                </div>
                            </div>
                            <div class="capability">
                                <div class="capability-icon art">🎨</div>
                                <div>
                                    <h4>Kandinsky 3.0</h4>
                                    <p>Генерация изображений по описанию</p>
                                </div>
                            </div>
                            <div class="capability">
                                <div class="capability-icon search">🔍</div>
                                <div>
                                    <h4>Умный поиск</h4>
                                    <p>Актуальная информация из интернета</p>
                                </div>
                            </div>
                            <div class="capability">
                                <div class="capability-icon memory">🧩</div>
                                <div>
                                    <h4>Векторная память</h4>
                                    <p>Запоминаю наши разговоры</p>
                                </div>
                            </div>
                        </div>
                        <p class="welcome-footer">Задайте любой вопрос или попросите создать изображение!</p>
                    </div>
                `;
                
                this.messageCount = 0;
                this.imageCount = 0;
                this.updateStats();
            } else {
                alert('Ошибка при очистке чата');
            }
        } catch (error) {
            console.error('Ошибка при очистке чата:', error);
            alert('Произошла ошибка при очистке чата');
        }
    }
    
    // Управление боковой панелью
    toggleSidebar() {
        if (!this.sidebar) return;
        this.sidebar.classList.toggle('collapsed');
    }
    
    startNewChat() {
        this.clearChat();
    }
    
    openSettings() {
        alert('Настройки пока не реализованы');
    }
    
    toggleTheme() {
        // Пока просто уведомление, позже можно добавить светлую тему
        alert('Переключение темы пока не реализовано');
    }
    
    searchHistory(query) {
        // Поиск по истории - пока заглушка
        console.log('Поиск по истории:', query);
    }
    
    handleResize() {
        // Обработчик изменения размера экрана
        // В будущем можно добавить дополнительную логику
    }
    
    // ✨ НОВОЕ: Загрузка статистики адаптивного сознания
    async loadConsciousnessStats() {
        try {
            const response = await fetch('/api/consciousness/stats');
            const data = await response.json();
            
            if (window.consciousnessIndicator && data.status === 'active') {
                const stats = data.stats;
                
                // Подготавливаем данные для индикатора
                const consciousnessData = {
                    status: 'Активно',
                    activations: stats.integration_stats.consciousness_activations,
                    mode: 'standard', // Будет обновляться в реальном времени
                    activePatterns: 0, // Будет обновляться в реальном времени
                    thinkingDepth: stats.consciousness_state.neural_network_density / 100,
                    innovationPotential: stats.consciousness_state.neural_network_density / 100,
                    totalPatterns: stats.total_cognitive_patterns,
                    adaptationEvents: stats.evolution_activity.adaptation_events,
                    active: stats.integration_stats.consciousness_activations > 0
                };
                
                window.consciousnessIndicator.updateStatus(consciousnessData);
            }
        } catch (error) {
            console.error('Ошибка загрузки статистики сознания:', error);
        }
    }
}

// Инициализация при загрузке DOM
document.addEventListener('DOMContentLoaded', () => {
    window.chatInterface = new ChatInterface();
});

// Экспорт для использования в других скриптах
if (typeof module !== 'undefined' && module.exports) {
    module.exports = ChatInterface;
}