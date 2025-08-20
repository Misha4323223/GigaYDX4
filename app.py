import os
import logging
import base64
from flask import Flask, render_template, request, jsonify, session
from werkzeug.middleware.proxy_fix import ProxyFix
from gigachat_model import GigaChatModel
from kandinsky_service import KandinskyService

# Setup logging
logging.basicConfig(level=logging.DEBUG)

# Create Flask app
app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "your-secret-key-here")
app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)

# Initialize GigaChat model and Kandinsky service
ai_model = GigaChatModel()

# Initialize Kandinsky service with environment variables
kandinsky_api_key = os.environ.get("KANDINSKY_API_KEY")
kandinsky_secret_key = os.environ.get("KANDINSKY_SECRET_KEY")

if kandinsky_api_key and kandinsky_secret_key:
    kandinsky_service = KandinskyService(kandinsky_api_key, kandinsky_secret_key)
    logging.info("Kandinsky сервис инициализирован с ключами из переменных окружения")
else:
    kandinsky_service = None
    logging.warning("Kandinsky API ключи не найдены в переменных окружения. Генерация изображений недоступна.")

@app.route('/')
def index():
    """Главная страница чата"""
    if 'chat_history' not in session:
        session['chat_history'] = []
    return render_template('chat.html')

@app.route('/api/chat', methods=['POST'])
def chat():
    """API endpoint для отправки сообщений в чат"""
    try:
        data = request.get_json()
        user_message = data.get('message', '').strip()
        
        if not user_message:
            return jsonify({'error': 'Сообщение не может быть пустым'}), 400
        
        # Получаем историю чата из сессии
        if 'chat_history' not in session:
            session['chat_history'] = []
        
        # Добавляем сообщение пользователя в историю
        session['chat_history'].append({
            'role': 'user',
            'content': user_message
        })
        
        # Генерируем ответ через GigaChat (он сам решит, нужно ли изображение)
        ai_response = ai_model.generate_response(user_message, session['chat_history'], kandinsky_service)
        
        # Проверяем, содержит ли ответ информацию об изображении
        if isinstance(ai_response, dict) and ai_response.get('type') == 'image':
            # GigaChat решил создать изображение
            image_data_url = f"data:image/png;base64,{ai_response['image_data']}"
            
            # Добавляем ответ с изображением в историю
            session['chat_history'].append({
                'role': 'assistant',
                'content': ai_response['message'],
                'type': 'image',
                'prompt': ai_response['prompt'],
                'service': ai_response['service'],
                'has_image': True
            })
            
            session.modified = True
            
            return jsonify({
                'response': ai_response['message'],
                'type': 'image',
                'image_url': image_data_url,
                'prompt': ai_response['prompt'],
                'service': ai_response['service'],
                'status': 'success'
            })
        
        # Добавляем ответ AI в историю
        session['chat_history'].append({
            'role': 'assistant',
            'content': ai_response
        })
        
        # Ограничиваем историю последними 20 сообщениями для экономии памяти
        if len(session['chat_history']) > 20:
            session['chat_history'] = session['chat_history'][-20:]
        
        session.modified = True
        
        return jsonify({
            'response': ai_response,
            'status': 'success'
        })
        
    except Exception as e:
        logging.error(f"Ошибка при обработке сообщения: {str(e)}")
        return jsonify({
            'error': 'Произошла ошибка при генерации ответа. Попробуйте еще раз.',
            'status': 'error'
        }), 500

@app.route('/api/clear', methods=['POST'])
def clear_chat():
    """Очистка истории чата"""
    session['chat_history'] = []
    session.modified = True
    return jsonify({'status': 'success', 'message': 'История чата очищена'})

@app.route('/api/history', methods=['GET'])
def get_history():
    """Получение истории чата"""
    history = session.get('chat_history', [])
    return jsonify({'history': history})

@app.route('/api/model_status', methods=['GET'])
def model_status():
    """Проверка статуса модели"""
    status = ai_model.get_status()
    return jsonify(status)

@app.route('/api/image_status', methods=['GET'])  
def image_status():
    """Проверка статуса сервиса генерации изображений"""
    if kandinsky_service:
        kandinsky_status = kandinsky_service.get_service_status()
    else:
        kandinsky_status = {
            'status': 'error',
            'message': 'API ключи не настроены',
            'available': False
        }
    
    return jsonify({
        'kandinsky': kandinsky_status,
        'service': 'Kandinsky 3.0'
    })

@app.route('/api/kandinsky/styles', methods=['GET'])
def kandinsky_styles():
    """Получение доступных стилей Kandinsky"""
    if not kandinsky_service:
        return jsonify({
            'error': 'Kandinsky API ключи не настроены',
            'status': 'error'
        }), 500
    
    try:
        styles = kandinsky_service.get_available_styles()
        return jsonify({
            'styles': styles,
            'status': 'success'
        })
    except Exception as e:
        logging.error(f"Ошибка получения стилей Kandinsky: {str(e)}")
        return jsonify({
            'error': 'Не удалось получить список стилей',
            'status': 'error'
        }), 500

@app.route('/api/memory/stats', methods=['GET'])
def memory_stats():
    """Получить статистику векторной памяти"""
    try:
        stats = ai_model.get_memory_stats()
        return jsonify({
            'status': 'success',
            'stats': stats
        })
    except Exception as e:
        logging.error(f"Ошибка получения статистики памяти: {str(e)}")
        return jsonify({
            'error': 'Не удалось получить статистику памяти',
            'status': 'error'
        }), 500

@app.route('/api/memory/preferences', methods=['GET'])
def memory_preferences():
    """Получить предпочтения пользователя из памяти"""
    try:
        preferences = ai_model.vector_memory.get_user_preferences()
        return jsonify({
            'status': 'success',
            'preferences': preferences
        })
    except Exception as e:
        logging.error(f"Ошибка получения предпочтений: {str(e)}")
        return jsonify({
            'error': 'Не удалось получить предпочтения пользователя',
            'status': 'error'
        }), 500

# API маршрут для получения статистики поисковой системы
@app.route('/api/search/stats', methods=['GET'])
def get_search_stats():
    """Получение статистики локальной поисковой системы"""
    try:
        search_service = ai_model.search_service
        stats = search_service.get_stats()
        
        return jsonify({
            'status': 'active' if stats.get('pimashin_api_enabled', False) else 'disabled',
            'stats': stats,
            'components': {
                'pimashin_api': 'Локальный поисковый клиент',
                'search_service': 'Поисковый сервис'
            }
        })
    except Exception as e:
        logging.error(f"Ошибка при получении статистики поиска: {e}")
        return jsonify({'error': str(e)}), 500

# ✨ НОВОЕ: API для получения статистики адаптивного сознания
@app.route('/api/consciousness/stats', methods=['GET'])
def get_consciousness_stats():
    """Получение статистики адаптивного сознания"""
    try:
        consciousness_stats = ai_model.consciousness_integration.get_integration_stats()
        
        return jsonify({
            'status': 'active',
            'stats': consciousness_stats,
            'components': {
                'adaptive_consciousness': 'Адаптивное сознание',
                'cognitive_patterns': 'Когнитивные паттерны',
                'neural_metaplasticity': 'Нейронная метапластичность',
                'evolutionary_algorithms': 'Эволюционные алгоритмы'
            }
        })
    except Exception as e:
        logging.error(f"Ошибка при получении статистики сознания: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/status_indicators')
def status_indicators():
    """Возвращает HTML с индикаторами статуса"""
    
    # Получаем состояние всех систем
    search_status = ai_model.search_service.get_stats()
    semantic_status = {'enabled': True, 'total_analyzed': 0}  # Упрощенная статистика
    memory_status = ai_model.vector_memory.get_memory_stats()
    error_status = {'total_errors': 0, 'recent_errors': 0}  # Упрощенная статистика
    
    # ✨ НОВОЕ: Получаем состояние адаптивного сознания
    consciousness_status = ai_model.consciousness_integration.get_integration_stats()
    
    return render_template('memory_indicator.html', memory_stats=memory_status) + \
           render_template('semantic_indicator.html', semantic_stats=semantic_status) + \
           render_template('smart_search_indicator.html', search_stats=search_status) + \
           render_template('consciousness_indicator.html', consciousness_stats=consciousness_status)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
