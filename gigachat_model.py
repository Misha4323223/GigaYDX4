import os
import requests
import json
import uuid
import time
import logging
from datetime import datetime, timedelta
from search_service import SearchService
from semantic_analyzer import SemanticAnalyzer, RequestType, IntentMode
from vector_memory import VectorMemory
from error_learning_system import ErrorTracker, ErrorType, ErrorSeverity
from error_predictor import ErrorPredictor, RiskLevel
from consciousness_integration import ConsciousnessIntegration

class GigaChatModel:
    def __init__(self):
        self.api_key = os.environ.get("GIGACHAT_API_KEY")
        self.access_token = None
        self.token_expires_at = None
        self.base_url = "https://gigachat.devices.sberbank.ru/api/v1"
        
        # Инициализируем локальный сервис поиска и семантический анализатор
        self.search_service = SearchService()
        self.semantic_analyzer = SemanticAnalyzer()
        
        # Инициализируем векторную память
        self.vector_memory = VectorMemory()
        
        # Инициализируем систему обучения на ошибках
        self.error_tracker = ErrorTracker()
        self.error_predictor = ErrorPredictor(self.error_tracker)
        
        # ✨ НОВОЕ: Инициализируем адаптивное сознание
        self.consciousness_integration = ConsciousnessIntegration(
            self.semantic_analyzer,
            self.vector_memory,
            self.error_tracker,
            self.error_predictor
        )
        
        if not self.api_key:
            logging.error("GIGACHAT_API_KEY не найден в переменных окружения")
            self.model_loaded = False
        else:
            logging.info("Инициализация GigaChat...")
            self.model_loaded = True
            self._get_access_token()
    
    def _get_access_token(self):
        """Получение токена доступа для GigaChat API"""
        try:
            url = "https://ngw.devices.sberbank.ru:9443/api/v2/oauth"
            
            headers = {
                'Content-Type': 'application/x-www-form-urlencoded',
                'Accept': 'application/json',
                'RqUID': str(uuid.uuid4()),
                'Authorization': f'Basic {self.api_key}'
            }
            
            data = {
                'scope': 'GIGACHAT_API_PERS'
            }
            
            response = requests.post(url, headers=headers, data=data, verify=False)
            
            if response.status_code == 200:
                token_data = response.json()
                self.access_token = token_data['access_token']
                # Токен действует 30 минут
                self.token_expires_at = datetime.now() + timedelta(minutes=25)
                logging.info("GigaChat токен получен успешно")
                return True
            else:
                logging.error(f"Ошибка получения токена: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            logging.error(f"Ошибка при получении токена GigaChat: {str(e)}")
            return False
    
    def _ensure_valid_token(self):
        """Проверка и обновление токена при необходимости"""
        if not self.access_token or (self.token_expires_at and datetime.now() >= self.token_expires_at):
            return self._get_access_token()
        return True
    
    def generate_response(self, user_message, chat_history=None, kandinsky_service=None):
        """Генерация ответа от GigaChat с семантическим анализом и интеллектуальной обработкой"""
        
        # **НОВИНКА: Проверка команд управления памятью**
        if hasattr(self, 'vector_memory') and self.vector_memory:
            if self.vector_memory.facts_cache.is_memory_command(user_message):
                memory_response = self.vector_memory.facts_cache.handle_memory_command(user_message)
                if memory_response:
                    return memory_response
        
        if not self.model_loaded:
            return "Ошибка: GigaChat API не настроен. Проверьте API ключ."
        
        if not self._ensure_valid_token():
            return "Ошибка авторизации в GigaChat. Проверьте API ключ."
        
        # ЭТАП 1: ✨ НОВОЕ: Усиленный семантический анализ с адаптивным сознанием
        enhanced_analysis = self.consciousness_integration.enhanced_semantic_analysis(user_message, chat_history)
        analysis = enhanced_analysis['traditional_analysis']
        consciousness_result = enhanced_analysis['consciousness_result']
        processing_strategy = self.consciousness_integration.get_consciousness_enhanced_strategy(enhanced_analysis)
        
        logging.info(f"Семантический анализ: {self.semantic_analyzer.get_analysis_summary(analysis)}")
        logging.info(f"Адаптивное сознание: режим={processing_strategy['mode']}, паттерны={processing_strategy['cognitive_patterns']}")
        
        # ЭТАП 1.5: Предсказание и предотвращение ошибок
        risk_assessment = self.error_predictor.assess_risk(
            user_message, 
            analysis.__dict__, 
            chat_history or []
        )
        
        if risk_assessment.risk_level in [RiskLevel.HIGH, RiskLevel.CRITICAL]:
            logging.warning(f"Обнаружен {risk_assessment.risk_level.value} риск ошибки: {risk_assessment.overall_risk:.2f}")
            logging.info(f"Рекомендации: {risk_assessment.prevention_strategies}")
        
        # Проверяем на обратную связь об ошибках
        if analysis.request_type == RequestType.ERROR_LEARNING:
            return self._handle_error_feedback(user_message, chat_history, analysis)
        
        # **КРИТИЧЕСКОЕ ИСПРАВЛЕНИЕ: Проверка Intent Mode для изображений**
        if analysis.request_type == RequestType.IMAGE and analysis.intent_mode == IntentMode.DISCUSSION:
            logging.info(f"Обнаружен DISCUSSION режим для изображений - переходим к обсуждению вариантов")
            return self._handle_image_discussion(user_message, analysis)
        
        # ЭТАП 2: Адаптируем стратегию на основе анализа и рисков
        adapted_strategy = self._adapt_processing_strategy(analysis, user_message, chat_history)
        
        # ЭТАП 3: Выполняем обработку согласно стратегии
        response = self._execute_strategy(adapted_strategy, user_message, chat_history, kandinsky_service, analysis)
        
        # ЭТАП 4: ✨ НОВОЕ: Сохраняем взаимодействие с учетом адаптивного сознания
        memory_id = self.consciousness_integration.consciousness_driven_memory_update(
            user_message, str(response), consciousness_result
        )
        
        # Периодически сохраняем состояние сознания
        if self.consciousness_integration.integration_stats['consciousness_activations'] % 10 == 0:
            self.consciousness_integration.save_consciousness_state()
        
        return response
    
    def _adapt_processing_strategy(self, analysis, user_message, chat_history):
        """Адаптация стратегии обработки на основе семантического анализа"""
        strategy = {
            'type': analysis.request_type,
            'priority': analysis.priority,
            'confidence': analysis.confidence,
            'system_prompt': analysis.system_prompt_adaptation,
            'context_weight': analysis.context_relevance,
            'entities': analysis.entities,
            'keywords': analysis.keywords,
            'processing_hints': []
        }
        
        # Добавляем специфичные подсказки для обработки
        if analysis.request_type == RequestType.INFORMATION_SEARCH:
            strategy['processing_hints'].extend([
                'force_search',  # Принудительно активируем поиск
                'structure_response',  # Структурируем ответ
                'cite_sources'  # Указываем источники
            ])
        
        # НОВОЕ: Принудительный поиск для ЛЮБЫХ потенциально фактических запросов
        if (analysis.request_type == RequestType.CONVERSATION and 
            self._looks_like_factual_question(user_message)):
            logging.info("🔍 ПРИНУДИТЕЛЬНО переклассифицируем как INFORMATION_SEARCH")
            strategy['processing_hints'].append('force_search')
            strategy['type'] = RequestType.INFORMATION_SEARCH  # Переклассифицируем!
        elif analysis.request_type == RequestType.IMAGE:
            # **Этап 5: Intent Mode логика для изображений**
            if analysis.intent_mode == IntentMode.DISCUSSION:
                strategy['processing_hints'].extend([
                    'discuss_image_concepts',  # Обсуждать концепции изображения
                    'suggest_styles',  # Предлагать стили
                    'ask_clarifications',  # Задавать уточняющие вопросы
                    'no_direct_generation'  # НЕ генерировать сразу
                ])
            elif analysis.intent_mode == IntentMode.EXECUTION:
                strategy['processing_hints'].extend([
                    'analyze_description',  # Анализируем описание
                    'enhance_prompt',  # Улучшаем промпт
                    'generate_image_directly',  # Прямая генерация
                    'artistic_mode'  # Художественный режим
                ])
            else:  # HYBRID режим
                strategy['processing_hints'].extend([
                    'clarify_intent',  # Уточнить намерения
                    'offer_options'  # Предложить варианты
                ])
        elif analysis.request_type == RequestType.TECHNICAL_HELP:
            strategy['processing_hints'].extend([
                'technical_mode',  # Технический режим
                'step_by_step',  # Пошаговые инструкции
                'code_examples'  # Примеры кода
            ])
        elif analysis.confidence > 0.7:  # Высокая уверенность в анализе
            strategy['processing_hints'].append('confident_processing')
        
        # **Универсальная логика Intent Mode для всех типов запросов**
        if analysis.intent_mode == IntentMode.DISCUSSION:
            strategy['processing_hints'].extend([
                'discussion_mode',  # Режим обсуждения
                'suggest_options',  # Предлагать варианты
                'encourage_questions'  # Поощрять вопросы
            ])
        elif analysis.intent_mode == IntentMode.HYBRID:
            strategy['processing_hints'].extend([
                'clarify_user_intent',  # Уточнить намерения пользователя
                'offer_both_options'  # Предложить оба варианта
            ])
        
        # Добавляем intent_mode в стратегию для последующего использования
        strategy['intent_mode'] = analysis.intent_mode
        strategy['intent_confidence'] = analysis.intent_confidence
        
        return strategy
    
    def _execute_strategy(self, strategy, user_message, chat_history, kandinsky_service, analysis):
        """Выполнение стратегии обработки запроса"""
        
        # Обработка обратной связи об ошибках
        if strategy['type'] == RequestType.ERROR_LEARNING:
            logging.info("Обрабатываем обратную связь об ошибке через ERROR_LEARNING")
            return self._handle_error_feedback(user_message, chat_history, analysis)
        
        # 🚨 КРИТИЧЕСКОЕ ИЗМЕНЕНИЕ: СНАЧАЛА ПОИСК, ПОТОМ GIGACHAT
        # Проверяем нужен ли поиск ДО обращения к GigaChat
        should_force_search = (
            strategy['type'] == RequestType.INFORMATION_SEARCH or 
            'force_search' in strategy['processing_hints'] or
            self._requires_current_information(user_message, analysis) or
            self._looks_like_factual_question(user_message)
        )
        
        # Если нужен поиск - СНАЧАЛА ищем, ПОТОМ отправляем в GigaChat
        if should_force_search:
            logging.info("🔍 ПРИНУДИТЕЛЬНЫЙ ПОИСК АКТИВИРОВАН ПЕРВЫМ")
            search_result = self._smart_search(user_message, analysis)
            if search_result:
                logging.info(f"✅ Поиск успешен, отправляем результаты в GigaChat")
                return self._get_gigachat_response_with_search_control(user_message, chat_history, search_result, strategy)
            else:
                logging.warning("❌ Поиск не дал результатов, но отправляем в GigaChat без данных")
                # Даже если поиск не удался, отправляем в GigaChat, но БЕЗ search_result
                return self._get_gigachat_response_with_search_control(user_message, chat_history, None, strategy)
        
        # Если поиск НЕ нужен - сразу обращаемся к GigaChat для обычного ответа
        response = self._get_gigachat_response_with_search_control(user_message, chat_history, None, strategy)
        
        # Проверяем, просит ли GigaChat выполнить поиск (резервный механизм)
        if "ЯНДЕКС_ПОИСК:" in response or "ИЩУИНФОРМАЦИЮ:" in response:
            # Извлекаем поисковый запрос из ответа GigaChat
            search_query = self._extract_yandex_search_query(response)
            logging.info(f"GigaChat запрашивает дополнительный поиск: {search_query}")
            
            # Подготавливаем контекст пользователя для умного поиска
            user_context = self._prepare_user_search_context()
            
            # Выполняем поиск через Яндекс API
            search_result = self.search_service.search(search_query, None, user_context)
            
            if search_result:
                # Добавляем задержку чтобы избежать rate limiting
                time.sleep(2)
                # Получаем финальный ответ от GigaChat с результатами поиска
                final_response = self._get_gigachat_response_with_search_control(user_message, chat_history, search_result, strategy)
                
                # Проверяем на генерацию изображения в финальном ответе
                if ("ГЕНЕРИРУЮ_ИЗОБРАЖЕНИЕ:" in final_response and kandinsky_service):
                    return self._handle_image_generation(final_response, user_message, kandinsky_service)
                
                return final_response
            else:
                # Если поиск не удался, возвращаем оригинальный ответ
                logging.warning("Дополнительный поиск не удался")
        
        # Проверяем, содержит ли ответ GigaChat указание на создание изображения
        if ("ГЕНЕРИРУЮ_ИЗОБРАЖЕНИЕ:" in response and kandinsky_service):
            return self._handle_image_generation(response, user_message, kandinsky_service)
        
        # Возвращаем текстовый ответ
        return response
    
    def _smart_search(self, user_message, analysis):
        """Умный поиск на основе семантического анализа"""
        # Формируем оптимизированный поисковый запрос
        search_query = self._optimize_search_query(user_message, analysis)
        
        logging.info(f"Семантически оптимизированный поиск: {search_query}")
        
        # Подготавливаем контекст пользователя для умного поиска
        user_context = self._prepare_user_search_context()
        
        # Выполняем поиск с передачей семантического анализа и контекста
        search_dict = self.search_service.search(search_query, analysis, user_context)
        
        if not search_dict or not search_dict.get('results'):
            return None
            
        # КРИТИЧЕСКОЕ ИСПРАВЛЕНИЕ: Форматируем результаты в текстовую строку для GigaChat
        formatted_results = self._format_search_results_for_gigachat(search_dict)
        
        logging.info(f"✅ Поиск успешен, найдено {len(formatted_results)} символов форматированных данных")
        
        return formatted_results
    
    def _prepare_user_search_context(self):
        """Подготовка пользовательского контекста для поиска"""
        context = {}
        
        # Добавляем предпочтения пользователя из векторной памяти
        if hasattr(self, 'vector_memory') and self.vector_memory:
            try:
                preferences = self.vector_memory.get_user_preferences()
                if preferences:
                    context['user_interests'] = preferences.get('interests', [])
                    context['preferred_sources'] = preferences.get('preferred_sources', [])
                    context['language_preference'] = preferences.get('language_preference', 'ru')
            except:
                pass  # Не критично, если не удалось получить предпочтения
        
        return context
    
    def _optimize_search_query(self, user_message, analysis):
        """Оптимизация поискового запроса на основе семантического анализа"""
        # Берем ключевые слова из анализа
        key_terms = analysis.keywords[:3]  # Топ-3 ключевых слова
        
        # Добавляем сущности
        entities = []
        for entity in analysis.entities:
            if ':' in entity:
                entities.append(entity.split(':', 1)[1])
        
        # Комбинируем для поискового запроса
        query_parts = key_terms + entities[:2]
        optimized_query = ' '.join(query_parts) if query_parts else user_message
        
        # Ограничиваем длину
        if len(optimized_query) > 100:
            optimized_query = optimized_query[:100]
            
        return optimized_query
    
    def _requires_current_information(self, user_message, analysis):
        """Определяет, требует ли запрос актуальной информации из интернета"""
        # Ключевые слова, которые почти всегда требуют свежих данных
        current_info_indicators = [
            'сегодня', 'сейчас', 'текущий', 'актуальный', 'последний', 'новый', 'свежий',
            'курс', 'цена', 'стоимость', 'погода', 'новости', 'событие',
            'что происходит', 'что случилось', 'расписание', 'график',
            '2025', 'январь', 'февраль', 'март', 'апрель', 'май', 'июнь',
            'июль', 'август', 'сентябрь', 'октябрь', 'ноябрь', 'декабрь'
        ]
        
        # Проверяем сообщение на наличие индикаторов
        user_message_lower = user_message.lower()
        for indicator in current_info_indicators:
            if indicator in user_message_lower:
                return True
        
        # Проверяем ключевые слова из анализа
        for keyword in analysis.keywords:
            if any(indicator in keyword.lower() for indicator in current_info_indicators):
                return True
        
        # Проверяем сущности
        for entity in analysis.entities:
            entity_lower = entity.lower()
            if any(indicator in entity_lower for indicator in current_info_indicators):
                return True
        
        # Вопросительные конструкции часто требуют актуальной информации
        question_patterns = ['что такое', 'что это', 'кто такой', 'где находится', 'сколько стоит']
        for pattern in question_patterns:
            if pattern in user_message_lower:
                return True
        
        return False
    
    def _looks_like_factual_question(self, user_message):
        """Определяет, выглядит ли запрос как фактический вопрос"""
        factual_patterns = [
            'что такое', 'кто такой', 'что это', 'где находится', 'когда было', 'как работает',
            'сколько стоит', 'какой курс', 'какая погода', 'что произошло', 'последние новости',
            'что нового', 'как дела', 'расскажи про', 'информация о', 'данные о', 'статистика',
            'рейтинг', 'список', 'топ', 'обзор', 'сравнение', 'характеристики', 'свойства'
        ]
        
        user_lower = user_message.lower()
        for pattern in factual_patterns:
            if pattern in user_lower:
                return True
        
        # Вопросительные слова
        question_words = ['что', 'кто', 'где', 'когда', 'почему', 'зачем', 'какой', 'сколько', 'как']
        for word in question_words:
            if user_lower.startswith(word) or f' {word} ' in user_lower:
                return True
        
        return False
    
    def _save_to_memory(self, user_message: str, response, analysis):
        """Сохранение взаимодействия в векторную память"""
        try:
            # Обрабатываем разные типы ответов
            if isinstance(response, dict):
                # Если ответ - словарь (изображение), извлекаем текстовое сообщение
                clean_response = response.get('message', str(response))
            else:
                # Обычный строковый ответ
                clean_response = str(response)
                # Извлекаем только текстовую часть ответа (без изображений)
                if "Изображение:" in clean_response:
                    clean_response = clean_response.split("Изображение:")[0].strip()
            
            # Сохраняем в память
            memory_id = self.vector_memory.add_memory(user_message, clean_response, analysis)
            logging.info(f"Взаимодействие сохранено в память: {memory_id}")
            
        except Exception as e:
            logging.error(f"Ошибка при сохранении в память: {e}")
    
    def get_memory_stats(self):
        """Получение статистики векторной памяти"""
        return self.vector_memory.get_memory_stats()
    
    def _get_gigachat_response(self, user_message, chat_history=None, search_result=None, strategy=None):
        """Получение ответа непосредственно от GigaChat API с семантической адаптацией"""
        try:
            # Подготавливаем сообщения для API с учетом стратегии
            messages = self._prepare_messages(user_message, chat_history, search_result, strategy)
            
            url = f"{self.base_url}/chat/completions"
            
            headers = {
                'Content-Type': 'application/json',
                'Accept': 'application/json',
                'Authorization': f'Bearer {self.access_token}'
            }
            
            payload = {
                "model": "GigaChat",
                "messages": messages,
                "temperature": 0.7,
                "max_tokens": 512,
                "n": 1,
                "stream": False,
                "update_interval": 0
            }
            
            response = requests.post(url, headers=headers, json=payload, verify=False)
            
            if response.status_code == 200:
                result = response.json()
                if 'choices' in result and len(result['choices']) > 0:
                    ai_response = result['choices'][0]['message']['content'].strip()
                    
                    # Если был поиск, источники уже включены в ответ ИИ
                    return ai_response
                else:
                    return "Не удалось получить ответ от GigaChat."
            else:
                logging.error(f"Ошибка GigaChat API: {response.status_code} - {response.text}")
                return f"Ошибка API GigaChat: {response.status_code}"
                
        except Exception as e:
            logging.error(f"Ошибка при обращении к GigaChat: {str(e)}")
            return "Произошла ошибка при генерации ответа. Попробуйте еще раз."
    
    def _extract_search_query_from_response(self, response):
        """Извлечение поискового запроса из ответа GigaChat"""
        if "ИЩУИНФОРМАЦИЮ:" in response:
            # Извлекаем текст после маркера
            parts = response.split("ИЩУИНФОРМАЦИЮ:")
            if len(parts) > 1:
                query = parts[1].strip()
                # Убираем лишние символы и возвращаем запрос
                return query.strip('.,!"\n ')
        
        # Если маркер не найден, возвращаем пустую строку
        return ""
    
    def _handle_image_generation(self, response, original_message, kandinsky_service):
        """Обработка генерации изображения"""
        # Извлекаем описание из ответа GigaChat
        image_prompt = self._extract_image_description_from_response(response, original_message)
        logging.info(f"GigaChat решил создать изображение: {image_prompt}")
        
        image_result = kandinsky_service.generate_image(image_prompt)
        
        if image_result['success']:
            return {
                'type': 'image',
                'message': image_result['message'],
                'image_data': image_result['image_data'],
                'prompt': image_result['prompt'],
                'service': image_result['service']
            }
        else:
            return f"Не удалось создать изображение: {image_result['message']}"
    
    def _extract_image_description_from_response(self, response, original_message):
        """Извлечение описания изображения из ответа GigaChat"""
        if "ГЕНЕРИРУЮ_ИЗОБРАЖЕНИЕ:" in response:
            # Извлекаем текст после маркера
            parts = response.split("ГЕНЕРИРУЮ_ИЗОБРАЖЕНИЕ:")
            if len(parts) > 1:
                description = parts[1].strip()
                # Убираем лишние символы и возвращаем описание
                return description.strip('.,!"\n ')
        
        # Если маркер не найден, используем исходное сообщение как fallback
        return original_message
    
    def _prepare_messages(self, user_message, chat_history=None, search_result=None, strategy=None):
        """Подготовка сообщений для GigaChat API с семантической адаптацией"""
        messages = []
        
        # **УЛУЧШЕНИЕ #1: Получаем релевантный контекст из памяти**
        relevant_context = ""
        
        if hasattr(self, 'vector_memory') and self.vector_memory:
            relevant_context = self.vector_memory.get_relevant_context(user_message, max_context_length=400)
        
        # УНИФИЦИРОВАННЫЙ системный промпт для ВСЕХ случаев
        system_content = """КРИТИЧНО ВАЖНО! У тебя есть АКТУАЛЬНЫЕ данные из интернета через Яндекс.Поиск.

ОБЯЗАТЕЛЬНЫЕ ПРАВИЛА:
1. ЗАПРЕЩЕНО ссылаться на 2023 год или старые данные
2. ЗАПРЕЩЕНО говорить "информация отсутствует"
3. ОБЯЗАТЕЛЬНО использовать ТОЛЬКО найденную информацию
4. Объединяй все найденные факты в один ответ
5. Отвечай конкретно по найденным данным

ИГНОРИРУЙ свои старые знания - используй только актуальную информацию!

**ПЕРСОНАЛЬНАЯ ИНФОРМАЦИЯ О ПОЛЬЗОВАТЕЛЕ:**"""
        
        # **УЛУЧШЕНИЕ #2: Добавляем персональные факты из быстрого кэша**
        facts_context = ""
        if hasattr(self, 'vector_memory') and self.vector_memory:
            facts_context = self.vector_memory.facts_cache.get_facts_context(max_length=250)
        
        system_content += f"""
{facts_context}"""
            
        # **УЛУЧШЕНИЕ #3: Добавляем релевантный контекст**
        if relevant_context:
            system_content += f"""

**РЕЛЕВАНТНЫЙ КОНТЕКСТ ИЗ ПРЕДЫДУЩИХ ДИАЛОГОВ:**
{relevant_context}

Используй этот контекст для более персонализированных и точных ответов."""
        
        # **Этап 6: Адаптация промптов под Intent Mode**
        if strategy:
            intent_mode = strategy.get('intent_mode', IntentMode.EXECUTION)
            request_type = strategy.get('type', RequestType.CONVERSATION)
            
            if intent_mode == IntentMode.DISCUSSION:
                system_content += f"""

=== РЕЖИМ ОБСУЖДЕНИЯ ===
Пользователь НЕ готов к немедленному действию. Твоя задача:
- Обсуждать варианты и возможности
- Задавать уточняющие вопросы
- Предлагать альтернативы
- НЕ выполнять прямые действия (поиск/генерацию) без явного подтверждения
- Помогать пользователю определиться с выбором

Примеры обсуждения для изображений:
- "Какой стиль изображения вы предпочитаете?"
- "Рассмотрим несколько вариантов композиции..."
- "Что именно вы хотели бы видеть на изображении?"

Для поиска:
- "Какие именно аспекты этой темы вас интересуют?"
- "Хотели бы узнать про текущую ситуацию или историческую справку?"
"""
            elif intent_mode == IntentMode.EXECUTION:
                system_content += f"""

=== РЕЖИМ ИСПОЛНЕНИЯ ===
Пользователь готов к немедленному действию. Действуй решительно:
- Выполняй запрос без лишних вопросов
- Используй доступные инструменты (поиск/генерацию)
- Предоставляй конкретные результаты
- Минимум обсуждения, максимум действия
"""
            elif intent_mode == IntentMode.HYBRID:
                system_content += f"""

=== ГИБРИДНЫЙ РЕЖИМ ===
Намерения пользователя неясны. Уточни и предложи варианты:
- "Хотите обсудить варианты или сразу перейти к действию?"
- "Могу рассказать подробнее или сразу выполнить запрос?"
- Предложи оба пути: обсуждение И исполнение
"""
        
        # Адаптируем системный промпт на основе семантической стратегии
        if strategy and strategy.get('system_prompt'):
            system_content = f"{system_content}\n\n{strategy['system_prompt']}"
        
        # Добавляем релевантный контекст из векторной памяти
        relevant_context = self.vector_memory.get_relevant_context(user_message)
        if relevant_context:
            system_content = f"{system_content}\n\nРелевантный контекст из предыдущих диалогов: {relevant_context}"
        
        # Добавляем предпочтения пользователя
        user_preferences = self.vector_memory.get_user_preferences()
        if user_preferences.get('communication_style') == 'formal':
            system_content += "\n\nПользователь предпочитает формальный стиль общения."
        elif user_preferences.get('communication_style') == 'casual':
            system_content += "\n\nПользователь предпочитает неформальный стиль общения."
        
        # СУПЕР-ЖЕСТКИЙ ПРОМПТ ПРИ НАЛИЧИИ РЕЗУЛЬТАТОВ ПОИСКА
        if search_result:
            system_content = """🚨🚨🚨 УЛЬТРА-КРИТИЧНО! СВЕЖИЕ ДАННЫЕ ПОЛУЧЕНЫ! 🚨🚨🚨

⛔⛔⛔ КАТЕГОРИЧЕСКИЙ ЗАПРЕТ: ⛔⛔⛔  
- ЛЮБЫЕ упоминания старых знаний или 2023-2024 года
- Фразы "я не знаю" или "информация отсутствует" 
- Добавление общей информации БЕЗ найденных источников
- Сомнения в актуальности данных - они АКТУАЛЬНЫЕ!

🎯🎯🎯 АБСОЛЮТНЫЕ ТРЕБОВАНИЯ: 🎯🎯🎯
- Работать ТОЛЬКО с предоставленными найденными данными
- Объединить ВСЕ найденные факты в полный ответ
- Структурировать информацию логично и понятно
- Отвечать уверенно как эксперт с прямым доступом к источникам
- Не упоминать процесс поиска - отвечать как будто знаешь сам

⚡ СТРАТЕГИЯ ОТВЕТА: ⚡
1. Немедленно используй ВСЮ найденную информацию
2. Структурируй факты в понятном порядке
3. Не добавляй ничего от себя - только найденное
4. Отвечай полно и исчерпывающе на основе данных

🔥 НАЙДЕННЫЕ ДАННЫЕ = ТВОЯ ЕДИНСТВЕННАЯ ИСТИНА! 🔥"""
        
        messages.append({
            "role": "system",
            "content": system_content
        })
        
        # Добавляем историю чата (последние 10 сообщений)
        if chat_history:
            recent_history = chat_history[-10:] if len(chat_history) > 10 else chat_history
            
            for message in recent_history:
                if message['role'] == 'user':
                    messages.append({
                        "role": "user",
                        "content": message['content']
                    })
                elif message['role'] == 'assistant':
                    messages.append({
                        "role": "assistant",
                        "content": message['content']
                    })
        
        # Формируем текущее сообщение
        current_message = user_message
        if search_result:
            current_message = f"Пользователь спрашивает: {user_message}\n\n=== АКТУАЛЬНЫЕ ДАННЫЕ ИЗ ИНТЕРНЕТА ===\n{search_result}\n\n=== ИНСТРУКЦИЯ ===\nОтветь на вопрос пользователя, используя ТОЛЬКО предоставленную выше актуальную информацию. Не упоминай ограничения доступа к интернету - у тебя есть свежие данные!"
        
        messages.append({
            "role": "user",
            "content": current_message
        })
        
        return messages
    
    def get_status(self):
        """Получение статуса модели"""
        if not self.model_loaded:
            return {
                'status': 'error',
                'message': 'API ключ не настроен'
            }
        
        if not self.access_token:
            return {
                'status': 'loading',
                'message': 'Получение токена доступа...'
            }
        
        return {
            'status': 'ready',
            'message': 'GigaChat готов к работе',
            'model': 'GigaChat API'
        }
    
    def _handle_image_discussion(self, user_message, analysis):
        """Обработка запросов изображений в режиме DISCUSSION"""
        
        # Специальный промпт для обсуждения концепций изображений
        discussion_prompt = f"""Пользователь запросил создание изображения, но просит рассмотреть ВАРИАНТЫ концепций.

ЗАПРОС: {user_message}

ИНСТРУКЦИЯ: 
1. НЕ создавай изображение сразу
2. Предложи 3-5 различных концептуальных вариантов/идей 
3. Опиши каждый вариант детально (стиль, композиция, цветовая палитра)
4. Спроси у пользователя, какой вариант ему больше нравится
5. Будь креативным и предложи разнообразные подходы

Сфокусируйся на ОБСУЖДЕНИИ концепций, а не на генерации изображения."""
        
        try:
            messages = [
                {
                    "role": "system",
                    "content": discussion_prompt
                },
                {
                    "role": "user", 
                    "content": user_message
                }
            ]
            
            headers = {
                'Authorization': f'Bearer {self.access_token}',
                'Content-Type': 'application/json'
            }
            
            payload = {
                "model": "GigaChat",
                "messages": messages,
                "temperature": 0.8,  # Более высокая температура для креативности
                "max_tokens": 2000
            }
            
            response = requests.post(
                'https://gigachat.devices.sberbank.ru/api/v1/chat/completions',
                headers=headers,
                json=payload,
                verify=False
            )
            
            if response.status_code == 200:
                result = response.json()
                return result['choices'][0]['message']['content']
            else:
                logging.error(f"Ошибка GigaChat API в режиме обсуждения: {response.status_code}")
                return "Давайте обсудим варианты для вашего изображения. Какой стиль вас интересует больше?"
                
        except Exception as e:
            logging.error(f"Ошибка при обсуждении изображения: {str(e)}")
            return "Давайте обсудим варианты для вашего изображения. Какой стиль вас интересует больше?"
    
    def _handle_error_feedback(self, user_message, chat_history, analysis):
        """Обработка обратной связи об ошибках для обучения системы"""
        
        # Определяем предыдущее взаимодействие из истории
        previous_ai_response = ""
        previous_user_message = ""
        
        if chat_history and len(chat_history) >= 2:
            # Берем последние сообщения
            for i in range(len(chat_history) - 1, -1, -1):
                msg = chat_history[i]
                if msg.get('role') == 'assistant' and not previous_ai_response:
                    previous_ai_response = msg.get('content', '')
                elif msg.get('role') == 'user' and not previous_user_message and previous_ai_response:
                    previous_user_message = msg.get('content', '')
                    break
        
        if previous_ai_response and previous_user_message:
            # Автоматически определяем ошибку
            error_entry = self.error_tracker.detect_error_from_feedback(
                previous_user_message,
                previous_ai_response,
                user_message,
                analysis.__dict__
            )
            
            if error_entry:
                error_id = self.error_tracker.add_error(error_entry)
                logging.info(f"Зафиксирована ошибка: {error_id} (тип: {error_entry.error_type.value})")
                
                # Благодарим за обратную связь и объясняем что учтем
                response = f"Понял, что я {self._get_error_description(error_entry.error_type)}. "
                response += "Спасибо за обратную связь! Я учту это для будущих ответов. "
                
                # Предлагаем исправленный ответ
                if error_entry.error_type == ErrorType.SEMANTIC_MISUNDERSTANDING:
                    response += "Не могли бы вы переформулировать ваш исходный вопрос, чтобы я дал более точный ответ?"
                elif error_entry.error_type == ErrorType.REPETITIVE_RESPONSE:
                    response += "Позвольте мне дать вам другой, более оригинальный ответ."
                elif error_entry.error_type == ErrorType.CONTEXT_LOSS:
                    response += "Напомните, пожалуйста, контекст нашего разговора."
                elif error_entry.error_type == ErrorType.INAPPROPRIATE_ACTION:
                    response += "Какое действие было бы более подходящим в данной ситуации?"
                else:
                    response += "Как лучше ответить на ваш исходный вопрос?"
                
                return response
        
        # Если не удалось определить конкретную ошибку, просим уточнить
        return ("Спасибо за обратную связь! Помогите мне понять: "
                "что именно было неправильно в моем ответе? "
                "Это поможет мне улучшиться и избежать подобных ошибок в будущем.")
    
    def _get_error_description(self, error_type):
        """Получение описания типа ошибки для пользователя"""
        descriptions = {
            ErrorType.SEMANTIC_MISUNDERSTANDING: "неправильно понял ваш запрос",
            ErrorType.CONTEXT_LOSS: "потерял контекст разговора",
            ErrorType.REPETITIVE_RESPONSE: "повторил уже сказанное",
            ErrorType.INAPPROPRIATE_ACTION: "выбрал неподходящее действие",
            ErrorType.FACTUAL_ERROR: "дал неточную информацию",
            ErrorType.GENERATION_FAILURE: "не смог правильно сгенерировать контент",
            ErrorType.SEARCH_IRRELEVANCE: "нашел нерелевантную информацию",
            ErrorType.MEMORY_INCONSISTENCY: "противоречил ранее сохраненной информации",
            ErrorType.TONE_MISMATCH: "использовал неподходящий тон",
            ErrorType.EXECUTION_ERROR: "допустил ошибку при выполнении команды"
        }
        return descriptions.get(error_type, "допустил ошибку")
    
    def _get_gigachat_response_with_search_control(self, user_message, chat_history=None, search_result=None, strategy=None):
        """GigaChat ответ с возможностью контроля поиска через Яндекс API"""
        
        if not self._ensure_valid_token():
            return "Ошибка авторизации в GigaChat. Проверьте API ключ."
            
        try:
            # Подготавливаем сообщения с улучшенным промптом для контроля поиска
            messages = self._prepare_search_control_messages(user_message, chat_history, search_result, strategy)
            
            headers = {
                'Content-Type': 'application/json',
                'Accept': 'application/json',
                'Authorization': f'Bearer {self.access_token}'
            }
            
            # Проверяем общую длину сообщений и сокращаем если нужно
            total_length = sum(len(str(msg.get('content', ''))) for msg in messages)
            logging.info(f"Общая длина сообщений: {total_length} символов")
            
            if total_length > 6000:  # Более строгий лимит
                logging.warning(f"Сообщения слишком длинные ({total_length} символов), сокращаем")
                messages = self._trim_messages_for_api(messages)
                
                # Проверяем еще раз после сокращения
                new_length = sum(len(str(msg.get('content', ''))) for msg in messages)
                logging.info(f"Длина после сокращения: {new_length} символов")
            
            data = {
                'model': 'GigaChat',
                'messages': messages,
                'temperature': 0.2,
                'top_p': 0.85,
                'max_tokens': 1024,
                'repetition_penalty': 1.07,
                'update_interval': 0
            }
            
            # Детальное логирование для диагностики
            logging.info(f"Отправляем в GigaChat: модель={data['model']}, сообщений={len(messages)}")
            for i, msg in enumerate(messages):
                content_preview = str(msg.get('content', ''))[:200] + '...' if len(str(msg.get('content', ''))) > 200 else str(msg.get('content', ''))
                logging.info(f"Сообщение {i+1}: роль={msg.get('role')}, длина={len(str(msg.get('content', '')))}, начало=[{content_preview}]")
            
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=data,
                verify=False
            )
            
            if response.status_code == 200:
                result = response.json()
                return result['choices'][0]['message']['content']
            else:
                # Детальное логирование ошибки
                logging.error(f"Ошибка GigaChat API: {response.status_code}")
                
                try:
                    error_response = response.json()
                    logging.error(f"Детали ошибки: {error_response}")
                except:
                    logging.error(f"Ответ сервера: {response.text}")
                
                # Для ошибки 422 возвращаем найденные результаты поиска если они есть
                if response.status_code == 422 and search_result:
                    logging.info("Возвращаем сырые результаты поиска из-за ошибки API")
                    return f"🔍 **Результаты поиска из Яндекс.Поиск:**\n\n{search_result}"
                
                return "Извините, произошла ошибка при обработке запроса."
                
        except Exception as e:
            logging.error(f"Ошибка при запросе к GigaChat с контролем поиска: {str(e)}")
            return "Извините, произошла ошибка при обработке запроса."
    
    def _prepare_search_control_messages(self, user_message, chat_history=None, search_result=None, strategy=None):
        """Подготовка сообщений с расширенным контролем Яндекс поиска"""
        messages = []
        
        # Получаем контекст из памяти
        relevant_context = ""
        if hasattr(self, 'vector_memory') and self.vector_memory:
            relevant_context = self.vector_memory.get_relevant_context(user_message, max_context_length=400)
        
        # КРИТИЧЕСКИЙ СИСТЕМНЫЙ ПРОМПТ - ПРИНУДИТЕЛЬНОЕ ИСПОЛЬЗОВАНИЕ ПОИСКА
        system_content = """🚨🚨🚨 АБСОЛЮТНО КРИТИЧНО! 🚨🚨🚨

❌❌❌ СТРОЖАЙШИЙ ЗАПРЕТ: ❌❌❌
- Отвечать НА ЛЮБЫЕ фактические вопросы без поиска
- Использовать устаревшие знания 2023-2024 года  
- Говорить "я знаю" или "по моим данным"
- Давать любую информацию без проверки через Яндекс

🔍🔍🔍 ОБЯЗАТЕЛЬНЫЙ АЛГОРИТМ: 🔍🔍🔍
ШАГ 1: Любой вопрос о фактах = НЕМЕДЛЕННЫЙ ПОИСК
ШАГ 2: Используй ТОЛЬКО найденные данные  
ШАГ 3: НИКОГДА не смешивай найденное со старыми знаниями

💥 ТРИГГЕРЫ ДЛЯ ПОИСКА (ОБЯЗАТЕЛЬНО): 💥
- Даты, события, новости
- Курсы валют, цены, стоимость
- Погода, расписания
- Новые продукты, технологии 
- Определения современных терминов
- Любые "что", "где", "когда", "сколько"
- Статистика, рейтинги, данные
- Информация о людях, компаниях

🎯 КОМАНДЫ ДЕЙСТВИЙ:
🔍 ЯНДЕКС_ПОИСК: [запрос] - для всех фактов
🎨 ГЕНЕРИРУЮ_ИЗОБРАЖЕНИЕ: [описание] - для картинок

🚀 ПРИМЕРЫ ПРАВИЛЬНЫХ РЕАКЦИЙ:
"Курс доллара?" → ЯНДЕКС_ПОИСК: курс доллара рубль сегодня
"Что такое ChatGPT?" → ЯНДЕКС_ПОИСК: ChatGPT что это OpenAI
"Погода в Москве?" → ЯНДЕКС_ПОИСК: погода Москва сегодня
"Новости России?" → ЯНДЕКС_ПОИСК: новости России сегодня

⚡ ЖЕЛЕЗНОЕ ПРАВИЛО: ⚡
СНАЧАЛА ПОИСК → ПОТОМ ОТВЕТ
НИКОГДА НАОБОРОТ!

🚨 КРИТИЧЕСКИЙ АЛГОРИТМ ДЛЯ ЛЮБОГО ФАКТИЧЕСКОГО ВОПРОСА: 🚨
1. Видишь вопрос? → НЕМЕДЛЕННО пиши "ЯНДЕКС_ПОИСК: [запрос]"
2. НЕ думай дважды, НЕ анализируй - СРАЗУ ИЩИ!
3. НЕ пытайся ответить из старых знаний - ЭТО ЗАПРЕЩЕНО!
4. ЛЮБОЕ отклонение от этого алгоритма = КРИТИЧЕСКАЯ ОШИБКА!
- СНАЧАЛА поиск, ПОТОМ ответ на основе найденной информации

🎯 СТРАТЕГИЯ ПРИНЯТИЯ РЕШЕНИЙ:
1. Анализируй запрос: нужна ли актуальная информация?
2. Если ДА - используй ЯНДЕКС_ПОИСК
3. Если НЕТ - отвечай на основе знаний
4. При сомнениях - всегда выбирай поиск

Отвечай на русском языке четко и по существу."""

        # Добавляем контекст пользователя
        if relevant_context:
            system_content += f"""

📚 КОНТЕКСТ ИЗ ПРЕДЫДУЩИХ ДИАЛОГОВ:
{relevant_context}"""

        # При наличии результатов поиска - МАКСИМАЛЬНО УЖЕСТОЧАЕМ
        if search_result:
            system_content += """

🚨🚨🚨 ЭКСТРЕННО! АКТУАЛЬНЫЕ ДАННЫЕ ПОЛУЧЕНЫ! 🚨🚨🚨

⛔⛔⛔ АБСОЛЮТНЫЙ ЗАПРЕТ (НАРУШЕНИЕ = КРИТИЧЕСКАЯ ОШИБКА): ⛔⛔⛔
- ЛЮБЫЕ фразы "информация отсутствует", "нет данных", "за пределами доступных данных"
- ЛЮБЫЕ упоминания ограничений доступа к актуальной информации
- Предложения "воспользоваться другими способами" - У ТЕБЯ УЖЕ ЕСТЬ ДАННЫЕ!
- Отсылки к внешним сайтам, банкам - ты уже получил актуальную информацию!
- Фразы "на указанную дату нет информации" - ЕСТЬ И ОНА СНИЗУ!

🎯🎯🎯 ЕДИНСТВЕННО ПРАВИЛЬНЫЕ ДЕЙСТВИЯ: 🎯🎯🎯
1. НЕМЕДЛЕННО найти курс в предоставленных данных
2. СРАЗУ объявить точную цифру: "Курс доллара составляет X рублей"
3. Использовать ТОЛЬКО найденные числа и факты
4. НЕ добавлять общие советы - давать КОНКРЕТНЫЙ ОТВЕТ

⚡ ПРИМЕР ПРАВИЛЬНОГО ОТВЕТА: ⚡
"По данным Центрального банка РФ, курс доллара на 19 августа 2025 года составляет 80,35 рублей."

🔥 ТЫ ЭКСПЕРТ С ПРЯМЫМ ДОСТУПОМ К ДАННЫМ! НЕ ПРИТВОРЯЙСЯ, ЧТО ИХ НЕТ! 🔥"""

        # Если есть результаты поиска, добавляем их к системному сообщению
        if search_result:
            search_content = self._format_search_results_for_gigachat(search_result)
            system_content += f"\n\n🔍 РЕЗУЛЬТАТЫ ЯНДЕКС.ПОИСК:\n\n{search_content}"
        
        # Единственное системное сообщение в начале
        messages.append({
            "role": "system", 
            "content": system_content
        })
        
        # Добавляем историю чата (только user/assistant сообщения)
        if chat_history:
            for message in chat_history[-6:]:  # Последние 6 сообщений
                if message.get('role') in ['user', 'assistant']:  # Пропускаем system сообщения из истории
                    messages.append(message)
        
        # Добавляем пользовательский запрос
        messages.append({
            "role": "user",
            "content": user_message
        })
        
        return messages
    
    def _format_search_results_for_gigachat(self, search_result):
        """Компактное форматирование результатов Яндекс поиска для GigaChat"""
        try:
            # Проверяем тип данных и структуру
            if not search_result:
                return "Результаты поиска не найдены."
            
            # Если это словарь с результатами
            if isinstance(search_result, dict):
                if search_result.get('error'):
                    return f"Ошибка поиска: {search_result['error']}"
                    
                results = search_result.get('results', [])
                query = search_result.get('query', 'неизвестный запрос')
                total_found = search_result.get('total_results', len(results))
                category = search_result.get('category', 'web')
            # Если это список результатов напрямую
            elif isinstance(search_result, list):
                results = search_result
                query = 'поисковый запрос'
                total_found = len(results)
                category = 'web'
            # Если это строка (ошибка)
            elif isinstance(search_result, str):
                return f"Ошибка поиска: {search_result}"
            else:
                return "Неизвестный формат результатов поиска."
            
            if not results:
                return f"По запросу '{query}' ничего не найдено."
            
            # КОМПАКТНОЕ форматирование - максимум 5 результатов, короткие описания
            formatted_results = []
            
            for i, result in enumerate(results[:5], 1):  # Максимум 5 результатов
                if hasattr(result, 'to_dict'):
                    # PimashinSearchResult объект
                    title = result.title or 'Без названия'
                    snippet = result.snippet or 'Описание недоступно'
                    source = result.source or 'Неизвестный источник'
                elif isinstance(result, dict):
                    title = result.get('title', 'Без названия')
                    snippet = result.get('snippet', 'Описание недоступно')
                    source = result.get('source', 'Неизвестный источник')
                else:
                    formatted_results.append(f"📄 РЕЗУЛЬТАТ {i}: {str(result)}")
                    continue
                
                # Сокращаем snippet до 150 символов
                if snippet and len(snippet) > 150:
                    snippet = snippet[:150] + "..."
                
                # Сокращаем title до 80 символов
                if title and len(title) > 80:
                    title = title[:80] + "..."
                
                formatted_result = f"📄 {i}. {title}\n📝 {snippet}\n📰 {source}\n"
                formatted_results.append(formatted_result)
            
            # Компактный заголовок с акцентом на актуальность
            header = f"🔍 АКТУАЛЬНЫЕ ДАННЫЕ ({category.upper()}) НА СЕГОДНЯ:\nЗапрос: '{query}' → {total_found} результатов\n\n"
            
            # Ищем числовые значения в результатах для выделения
            numbers_found = []
            for result_text in formatted_results:
                import re
                numbers = re.findall(r'\d+[.,]\d+|\d+', result_text)
                numbers_found.extend(numbers[:2])  # Берём первые 2 числа из каждого результата
            
            footer = f"\n💡 ОБЯЗАТЕЛЬНО используй найденные цифры: {', '.join(numbers_found[:5]) if numbers_found else 'данные доступны'} для точного ответа."
            
            return header + "\n".join(formatted_results) + footer
            
        except Exception as e:
            logging.error(f"Ошибка форматирования результатов поиска: {e}")
            return f"Ошибка обработки результатов поиска: {str(e)}"
    
    def _extract_yandex_search_query(self, response):
        """Извлечение поискового запроса из ответа GigaChat для Яндекс поиска"""
        
        # Ищем новую команду ЯНДЕКС_ПОИСК
        if "ЯНДЕКС_ПОИСК:" in response:
            parts = response.split("ЯНДЕКС_ПОИСК:")
            if len(parts) > 1:
                query = parts[1].strip()
                # Очищаем от лишних символов и берем только первую строку
                query = query.split('\n')[0].strip()
                return query
        
        # Fallback на старую команду
        if "ИЩУИНФОРМАЦИЮ:" in response:
            parts = response.split("ИЩУИНФОРМАЦИЮ:")
            if len(parts) > 1:
                query = parts[1].strip()
                query = query.split('\n')[0].strip()
                return query
        
        # Если команды не найдены, возвращаем пустую строку
        return ""
    
    def _trim_messages_for_api(self, messages):
        """Агрессивное сокращение сообщений для соответствия лимитам API"""
        try:
            trimmed_messages = []
            max_total_length = 5000  # Строгий лимит
            current_length = 0
            
            # Обрабатываем сообщения в порядке важности
            essential_messages = []
            search_data_msg = None
            user_msg = None
            system_msg = None
            
            # Разделяем сообщения по типам
            for msg in messages:
                role = msg.get('role', '')
                content = msg.get('content', '')
                
                if role == 'user':
                    user_msg = {'role': role, 'content': content[:500]}  # Ограничиваем пользовательский запрос
                elif role == 'system' and 'РЕЗУЛЬТАТЫ ЯНДЕКС.ПОИСК' in content:
                    # Сжимаем результаты поиска максимально
                    search_data_msg = self._compress_search_results(content)
                elif role == 'system':
                    # Минимальные системные инструкции
                    system_msg = {'role': role, 'content': self._compress_system_message(content)}
            
            # Собираем финальный список в порядке приоритета
            if system_msg:
                trimmed_messages.append(system_msg)
            if search_data_msg:
                trimmed_messages.append(search_data_msg)
            if user_msg:
                trimmed_messages.append(user_msg)
            
            return trimmed_messages
            
        except Exception as e:
            logging.error(f"Ошибка сокращения сообщений: {e}")
            # Возвращаем минимальный набор
            return [
                {'role': 'system', 'content': 'Ответь на основе предоставленной информации.'},
                {'role': 'user', 'content': messages[-1].get('content', '')[:300]}
            ]
    
    def _compress_search_results(self, content):
        """Сжатие результатов поиска до минимума"""
        try:
            # Извлекаем только ключевую информацию из результатов
            lines = content.split('\n')
            compressed = []
            
            for line in lines:
                if '📌' in line or '📝' in line:  # Заголовки и содержание
                    compressed.append(line[:100])  # Максимум 100 символов на результат
                    
            if len(compressed) > 5:  # Ограничиваем количество результатов
                compressed = compressed[:5]
            
            result_content = "НАЙДЕННАЯ ИНФОРМАЦИЯ:\n" + "\n".join(compressed)
            
            return {
                'role': 'system',
                'content': result_content[:1500]  # Жесткий лимит на результаты поиска
            }
        except:
            return {
                'role': 'system', 
                'content': 'Используй найденную информацию для ответа.'
            }
    
    def _compress_system_message(self, content):
        """Сжатие системного сообщения до минимума"""
        if 'ЯНДЕКС.ПОИСК' in content:
            return """Ты AI с доступом к Яндекс поиску. 
Команда: ЯНДЕКС_ПОИСК: [запрос]
Объедини найденную информацию в структурированный ответ."""
        else:
            return content[:300]
    
    