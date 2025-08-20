# BOOOMERANGS AI - Чат с Kandinsky 3.0

## Overview

The BOOOMERANGS AI project is a web-based AI chat application featuring an **adaptive consciousness architecture**. Its primary goal is to provide a multi-functional chatbot capable of generating text, creating visual content, and performing intelligent internet searches. The system integrates key Russian AI services for text and image generation and utilizes advanced search capabilities. The project aims to demonstrate the seamless integration of modern AI technologies to create intuitive and powerful user tools, offering a comprehensive and adaptable AI conversational experience.

Key Capabilities:
- Text generation using GigaChat.
- Image generation from text descriptions using Kandinsky 3.0.
- Extended internet search via PimashinAPI with specialized Russian language support.
- Semantic analysis of user queries for adaptive response strategies.
- Vector memory system for long-term context retention and personalization.
- Intelligent search system via PimashinAPI integration.

## User Preferences

- Язык интерфейса: Русский
- Стиль ответов: Профессиональный, без эмодзи
- Фокус на функциональности российских AI-сервисов
- Дизайн: Минималистичный темный интерфейс с градиентами
- Управление: Боковая панель управляется кликом по логотипу BOOOMERANGS AI
- Брендинг: Круглый логотип с текстом "BOOOMERANGS AI" (размер 72x72px)
- Логотип: Увеличен в 1.5 раза для лучшей видимости
- Документация: Требуется детальная фиксация всех разговоров и изменений для контекста будущих сессий

## Recent Changes (19 августа 2025)

### Yandex Cloud Search API - ПОЛНОСТЬЮ ИНТЕГРИРОВАН И РАБОТАЕТ
- **Статус**: ✅ УСПЕШНО заменен DuckDuckGo на Yandex Cloud Search API
- **Аутентификация**: ✅ Настроена аутентификация с YANDEX_API_KEY, YANDEX_FOLDER_ID, YANDEX_KEY_ID
- **Функциональность**: ✅ Мультисорсный поиск по lenta.ru, ria.ru, rt.com, tass.ru для комплексных результатов
- **GigaChat интеграция**: ✅ GigaChat самостоятельно инициирует поиск и объединяет результаты
- **Автоматизация**: ✅ Команда ЯНДЕКС_ПОИСК для автоматического управления поиском
- **Синтез результатов**: ✅ Система объединяет все найденные результаты в единый структурированный ответ
- **Исправления**: ✅ Решена проблема с ошибкой 422 (неправильный порядок системных сообщений)
- **Тестирование**: ✅ Полностью протестировано - система находит актуальную информацию и обрабатывает её через GigaChat

## System Architecture

The project is built on a modular architecture, with Flask serving as the backend framework. User request processing follows a 5-stage logic incorporating an error-learning system, predictive error detection, and adaptive strategies. A 5-stage intelligent search system is employed for search queries. The system features a revolutionary adaptive consciousness architecture with self-modifying code understanding, evolutionary cognitive patterns, and neural metaplasticity.

Core Components:
- **app.py**: Main Flask application for routing and frontend interaction.
- **gigachat_model.py**: Integrates GigaChat API, coordinates text generation, and orchestrates other services.
- **semantic_analyzer.py**: Determines query type, forms processing strategy, and recognizes error feedback.
- **vector_memory.py**: Manages long-term chat memory, context, and user preferences.
- **kandinsky_service.py**: Integrates Kandinsky 3.0 API for image generation.
- **search_service.py**: Coordinates intelligent internet search via PimashinAPI.
- **pimashin_api_client.py**: Client for PimashinAPI integration with Russian language optimization.
- **error_learning_system.py**: Tracks and catalogs errors for machine learning.
- **error_predictor.py**: Predicts errors based on context and history.
- **adaptive_consciousness.py**: Implements self-modifying cognitive patterns and evolutionary algorithms.
- **consciousness_integration.py**: Integrates adaptive consciousness with existing systems, including intelligent knowledge search via PimashinAPI.

Request Processing Logic (with Error Learning):
1.  **Semantic Analysis**: `SemanticAnalyzer` classifies the request, extracts entities, and defines strategy, recognizing error feedback.
2.  **Error Prediction**: `ErrorPredictor` assesses error risk and issues warnings if high.
3.  **Adaptive Strategy**: System adapts processing based on predicted risks and error prevention recommendations.
4.  **Intelligent Execution**: `GigaChat` processes requests cautiously at high risk; initiates learning on error feedback.
5.  **Saving and Learning**: `VectorMemory` saves interactions; `ErrorTracker` logs errors for future prevention.

Intelligent Search System (PimashinAPI Integration):
1.  **Query Analysis**: Semantic analysis and categorization of search requests.
2.  **PimashinAPI Search**: Specialized Russian language search with optimized results.
3.  **Content Processing**: Advanced filtering and ranking by relevance and quality.
4.  **Result Formatting**: Intelligent presentation of search results with metadata.
5.  **Cache Integration**: Smart caching system for improved performance.

Technological Stack:
-   **Backend**: Python 3.11, Flask, Gunicorn.
-   **Frontend**: Bootstrap 5, JavaScript.
-   **Database**: SQLAlchemy (configured).

UI/UX:
-   UI indicators for semantic analysis, AI memory status, and search system operation.
-   Animated progress bar.
-   Responsive design for mobile devices.
-   Interactive sidebar with smooth collapse/expand.
-   Clickable logo for sidebar control.
-   Hover effects and animations for enhanced user experience.

Image Generation Functions:
-   Supported commands: `нарисуй [описание]`, `создай изображение [описание]`, `сгенерируй изображение [описание]`, `/generate [описание]`.
-   Sizes: Up to 1024x1024 pixels.
-   Aspect Ratios: 1:1, 2:3, 3:2, 9:16, 16:9.
-   Max prompt length: 1000 characters.
-   Support for negative prompts and content moderation.

## External Dependencies

-   **GigaChat API**: For text generation and service coordination. Token obtained via OAuth.
-   **Kandinsky 3.0 API (Fusion Brain)**: For image generation.
    -   API Key and Secret Key managed via environment variables.
    -   Endpoint: `https://api-key.fusionbrain.ai/`.
    -   Model: Kandinsky Split 3.0 v3.0.
-   **PimashinAPI Search**: Specialized Russian language search API integration.
    -   Features: Russian language optimization, smart categorization, and fresh content support.
    -   High-quality search results with advanced filtering and relevance ranking.
    -   API Key managed via environment variables.
    -   Endpoint: Configured via PimashinAPI client with automatic fallback handling.