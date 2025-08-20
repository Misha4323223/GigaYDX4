"""
Интеграция адаптивной архитектуры сознания с существующей AI-системой

Этот модуль интегрирует:
- AdaptiveConsciousness (новая система)
- SemanticAnalyzer (существующая)
- VectorMemory (существующая)
- ErrorTracker (существующая)
- GigaChatModel (существующая)
"""

import logging
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
from adaptive_consciousness import AdaptiveConsciousness, CognitionType
from semantic_analyzer import SemanticAnalyzer, RequestType, IntentMode
from vector_memory import VectorMemory
from error_learning_system import ErrorTracker, ErrorType, ErrorSeverity
from error_predictor import ErrorPredictor
from pimashin_api_client import PimashinAPIClient


class ConsciousnessIntegration:
    """Интеграционный слой между адаптивным сознанием и существующей системой"""
    
    def __init__(self, semantic_analyzer: SemanticAnalyzer, vector_memory: VectorMemory, 
                 error_tracker: ErrorTracker, error_predictor: ErrorPredictor):
        """Инициализация интеграционного слоя"""
        
        # Существующие компоненты
        self.semantic_analyzer = semantic_analyzer
        self.vector_memory = vector_memory
        self.error_tracker = error_tracker
        self.error_predictor = error_predictor
        
        # Новая система адаптивного сознания
        self.consciousness = AdaptiveConsciousness()
        
        # Инициализируем локальную поисковую систему для поиска знаний
        self.pimashin_client = PimashinAPIClient()
        
        # Маппинг между существующими и новыми типами
        self.request_type_mapping = {
            RequestType.INFORMATION_SEARCH: CognitionType.PATTERN_RECOGNITION,
            RequestType.IMAGE: CognitionType.CREATIVE_SYNTHESIS,
            RequestType.CONVERSATION: CognitionType.SEMANTIC_FUSION,
            RequestType.CREATIVE_WRITING: CognitionType.CREATIVE_SYNTHESIS,
            RequestType.TECHNICAL_HELP: CognitionType.LOGICAL_DEDUCTION,
            RequestType.ERROR_LEARNING: CognitionType.ADAPTIVE_LEARNING,
            RequestType.MIXED: CognitionType.META_ANALYSIS
        }
        
        # Счетчики интеграции
        self.integration_stats = {
            'consciousness_activations': 0,
            'semantic_enhancements': 0,
            'memory_consciousness_syncs': 0,
            'error_driven_adaptations': 0,
            'knowledge_searches': 0,  # Новая метрика для локального поиска
            'fresh_content_requests': 0  # Метрика для свежего контента
        }
        
        logging.info("Интеграция адаптивного сознания инициализирована")
    
    def enhanced_semantic_analysis(self, user_message: str, chat_history: Optional[List[Dict]] = None) -> Dict[str, Any]:
        """Улучшенный семантический анализ с адаптивным сознанием"""
        
        # 🧠 НОВОЕ: Детектор продолжения темы
        is_continuation = self.semantic_analyzer.detect_continuation(user_message, chat_history)
        
        # Выполняем стандартный семантический анализ
        traditional_analysis = self.semantic_analyzer.analyze(user_message, chat_history)
        
        # Подготавливаем данные для сознания
        consciousness_input = {
            'user_message': user_message,
            'semantic_analysis': traditional_analysis.__dict__,
            'chat_history': chat_history or [],
            'timestamp': datetime.now().isoformat(),
            'is_continuation': is_continuation  # 🧠 НОВОЕ: передаем информацию о продолжении
        }
        
        # Подготавливаем контекст из векторной памяти
        memory_context = self._extract_memory_context(user_message)
        
        # Активируем адаптивное сознание
        consciousness_result = self.consciousness.think(consciousness_input, memory_context)
        
        # Обновляем статистику
        self.integration_stats['consciousness_activations'] += 1
        
        # Объединяем результаты
        enhanced_result = {
            'traditional_analysis': traditional_analysis,
            'consciousness_result': consciousness_result,
            'enhanced_insights': self._merge_insights(traditional_analysis, consciousness_result),
            'adaptive_recommendations': self._generate_adaptive_recommendations(consciousness_result),
            'processing_mode': self._determine_processing_mode(traditional_analysis, consciousness_result),
            'is_continuation': is_continuation  # 🧠 НОВОЕ: включаем в результат
        }
        
        logging.info(f"Активировано адаптивное сознание: {consciousness_result['active_patterns']}")
        
        return enhanced_result
    
    def _extract_memory_context(self, user_message: str) -> Dict[str, Any]:
        """Извлечение контекста из векторной памяти для сознания"""
        
        # Поиск релевантных воспоминаний
        similar_memories = self.vector_memory.search_similar(user_message, limit=3)
        
        # Получение персональных фактов
        user_preferences = self.vector_memory.get_user_preferences()
        
        # Получение персональных фактов из кэша
        personal_facts = {}
        if hasattr(self.vector_memory, 'facts_cache'):
            for key, fact in self.vector_memory.facts_cache.facts.items():
                personal_facts[key] = fact.value
        
        memory_context = {
            'similar_memories': [
                {
                    'content': memory.content,
                    'semantic_type': memory.semantic_type,
                    'importance': memory.importance_score,
                    'keywords': memory.keywords
                }
                for memory, similarity in similar_memories
            ],
            'user_preferences': user_preferences,
            'personal_facts': personal_facts,
            'memory_stats': {
                'total_memories': len(self.vector_memory.memories),
                'interaction_history': len([m for m in self.vector_memory.memories if m.access_count > 0])
            }
        }
        
        return memory_context
    
    def consciousness_enhanced_knowledge_search(self, query: str, enhanced_analysis: Dict[str, Any]) -> Optional[str]:
        """Улучшенный поиск знаний с учетом адаптивного сознания"""
        
        try:
            # Обновляем статистику
            self.integration_stats['knowledge_searches'] += 1
            
            # Определяем стратегию поиска на основе анализа сознания
            consciousness_result = enhanced_analysis.get('consciousness_result', {})
            processing_mode = enhanced_analysis.get('processing_mode', 'standard')
            traditional_analysis = enhanced_analysis.get('traditional_analysis')
            
            # Определяем временные потребности
            need_fresh_content = self._assess_freshness_need(query, consciousness_result, traditional_analysis)
            
            # Выбираем категорию поиска на основе типа запроса
            category = self._determine_search_category(traditional_analysis, consciousness_result)
            
            # Определяем количество результатов на основе сложности
            max_results = self._calculate_optimal_results_count(consciousness_result, processing_mode)
            
            if need_fresh_content:
                # Поиск свежего контента через локальную систему
                self.integration_stats['fresh_content_requests'] += 1
                results = self.pimashin_client.search_fresh_content(query, hours_back=24)
                search_type = "свежий контент"
            else:
                # Обычный поиск через локальную систему
                results = self.pimashin_client.search(query, category=category, max_results=max_results)
                search_type = "общий поиск"
            
            if not results:
                return None
            
            # Форматируем результаты с учетом режима обработки
            if results:
                formatted_results = self.pimashin_client.format_results_for_display(results, search_type)
            else:
                formatted_results = f"Локальный {search_type}: результаты не найдены."
            
            logging.info(f"Поиск знаний через сознание: найдено {len(results)} результатов ({search_type})")
            
            return formatted_results
            
        except Exception as e:
            logging.error(f"Ошибка поиска знаний через сознание: {e}")
            return None
    
    def _assess_freshness_need(self, query: str, consciousness_result: Dict, traditional_analysis) -> bool:
        """Оценка потребности в свежем контенте"""
        
        # Ключевые слова, указывающие на потребность в свежем контенте
        fresh_indicators = [
            'сегодня', 'вчера', 'сейчас', 'текущий', 'актуальный', 'последние',
            'свежий', 'новый', 'недавний', 'latest', 'current', 'recent', 'today'
        ]
        
        query_lower = query.lower()
        
        # Проверяем явные индикаторы
        if any(indicator in query_lower for indicator in fresh_indicators):
            return True
        
        # Проверяем тип запроса
        if traditional_analysis and traditional_analysis.request_type == RequestType.INFORMATION_SEARCH:
            # Для информационных запросов проверяем дополнительные факторы
            if 'новости' in query_lower or 'news' in query_lower:
                return True
        
        # Проверяем оценку сознания о необходимости актуальности
        meta_state = consciousness_result.get('meta_state', {})
        if meta_state.get('urgency_level', 0) > 0.7:
            return True
        
        return False
    
    def _determine_search_category(self, traditional_analysis, consciousness_result: Dict) -> str:
        """Определение категории поиска на основе анализа"""
        
        if not traditional_analysis:
            return 'web'
        
        # Маппинг типов запросов на категории PimashinAPI
        category_mapping = {
            RequestType.INFORMATION_SEARCH: 'web',
            RequestType.TECHNICAL_HELP: 'tech',
            RequestType.CREATIVE_WRITING: 'web',
            RequestType.CONVERSATION: 'web'
        }
        
        base_category = category_mapping.get(traditional_analysis.request_type, 'web')
        
        # Уточняем категорию на основе ключевых слов
        query_keywords = getattr(traditional_analysis, 'keywords', [])
        
        if any(kw in ['новости', 'события', 'происшествия'] for kw in query_keywords):
            return 'news'
        elif any(kw in ['программирование', 'технология', 'разработка', 'код'] for kw in query_keywords):
            return 'tech'
        elif any(kw in ['википедия', 'определение', 'что такое'] for kw in query_keywords):
            return 'wiki'
        elif any(kw in ['социальные', 'сети', 'обсуждение', 'мнение'] for kw in query_keywords):
            return 'social'
        
        return base_category
    
    def _calculate_optimal_results_count(self, consciousness_result: Dict, processing_mode: str) -> int:
        """Расчет оптимального количества результатов"""
        
        base_count = 5
        
        # Увеличиваем для сложных режимов
        if processing_mode in ['deep_creative', 'analytical']:
            base_count = 8
        elif processing_mode == 'consultative':
            base_count = 6
        
        # Корректируем на основе глубины мышления
        meta_state = consciousness_result.get('meta_state', {})
        thinking_depth = meta_state.get('thinking_depth', 0.5)
        
        if thinking_depth > 0.8:
            base_count += 3
        elif thinking_depth > 0.6:
            base_count += 1
        
        return min(base_count, 10)  # Максимум 10 результатов
    
    def _format_consciousness_search_results(self, results: List, processing_mode: str, search_type: str, category: str) -> str:
        """Форматирование результатов поиска с учетом режима обработки"""
        
        if not results:
            return ""
        
        # Заголовок в зависимости от типа поиска
        if search_type == "свежий контент":
            header = f"🔍 **Поиск свежего контента** (категория: {category})\n"
        else:
            header = f"🔍 **Интеллектуальный поиск** (категория: {category})\n"
        
        formatted_parts = [header]
        
        # Форматируем результаты в зависимости от режима
        for i, result in enumerate(results[:5], 1):  # Берем топ-5
            if not result.title or not result.content:
                continue
            
            # Ограничиваем длину в зависимости от режима
            if processing_mode == 'deep_creative':
                content_limit = 300  # Больше контента для творческого режима
            elif processing_mode == 'analytical':
                content_limit = 250  # Средне для аналитического
            else:
                content_limit = 200  # Стандартно
            
            content = result.content[:content_limit]
            if len(result.content) > content_limit:
                content += "..."
            
            formatted_result = f"**{i}. {result.title}**\n{content}"
            
            if result.url:
                formatted_result += f"\n🔗 {result.url}"
            
            # Добавляем метаинформацию
            meta_info = []
            if result.engine and result.engine != 'unknown':
                meta_info.append(f"Источник: {result.engine.title()}")
            
            if hasattr(result, 'published_date') and result.published_date:
                meta_info.append(f"Дата: {result.published_date}")
            
            if meta_info:
                formatted_result += f"\n*{' • '.join(meta_info)}*"
            
            formatted_parts.append(formatted_result)
        
        # Добавляем статистику
        unique_engines = len(set(r.engine for r in results if r.engine != 'unknown'))
        stats = f"\n📊 Найдено через {unique_engines} поисковых движков • Режим: {processing_mode}"
        formatted_parts.append(stats)
        
        return "\n\n".join(formatted_parts)
    
    def _merge_insights(self, traditional_analysis: Any, consciousness_result: Dict[str, Any]) -> Dict[str, Any]:
        """Объединение инсайтов из традиционного анализа и адаптивного сознания"""
        
        merged_insights = {
            'confidence_enhancement': 0.0,
            'processing_depth': consciousness_result['meta_state']['thinking_depth'],
            'innovation_potential': consciousness_result['meta_state']['innovation_potential'],
            'cognitive_strategies': consciousness_result['active_patterns'],
            'meta_insights': consciousness_result['meta_state']['meta_insights'],
            'enhanced_understanding': {}
        }
        
        # Сравниваем уверенность
        traditional_confidence = traditional_analysis.confidence
        consciousness_confidence = consciousness_result['result'].get('confidence_score', 0.5)
        
        merged_insights['confidence_enhancement'] = consciousness_confidence - traditional_confidence
        
        # Углубляем понимание типа запроса
        traditional_type = traditional_analysis.request_type
        if traditional_type in self.request_type_mapping:
            cognitive_type = self.request_type_mapping[traditional_type]
            merged_insights['enhanced_understanding'] = {
                'traditional_classification': traditional_type.value,
                'cognitive_approach': cognitive_type.value,
                'processing_complexity': consciousness_result['meta_state']['processing_complexity'],
                'adaptation_needed': consciousness_result['meta_state']['adaptation_need']
            }
        
        return merged_insights
    
    def _generate_adaptive_recommendations(self, consciousness_result: Dict[str, Any]) -> List[str]:
        """Генерация адаптивных рекомендаций на основе работы сознания"""
        
        recommendations = []
        meta_state = consciousness_result['meta_state']
        
        # Рекомендации по глубине мышления
        if meta_state['thinking_depth'] > 0.8:
            recommendations.append("Требуется глубокий анализ - активировать расширенное мышление")
        
        # Рекомендации по инновациям
        if meta_state['innovation_potential'] > 0.7:
            recommendations.append("Высокий потенциал инноваций - использовать творческие паттерны")
        
        # Рекомендации по адаптации
        if meta_state['adaptation_need'] > 0.6:
            recommendations.append("Требуется адаптация стратегии обработки")
        
        # Рекомендации по сложности
        if meta_state['processing_complexity'] > 0.7:
            recommendations.append("Высокая сложность - использовать мульти-этапный подход")
        
        # Анализ активных паттернов
        active_patterns = consciousness_result['active_patterns']
        if len(active_patterns) > 2:
            recommendations.append("Мульти-паттерновый подход - комбинировать стратегии")
        
        return recommendations
    
    def _determine_processing_mode(self, traditional_analysis: Any, consciousness_result: Dict[str, Any]) -> str:
        """Определение режима обработки на основе двух систем"""
        
        # Анализируем рекомендации сознания
        thinking_depth = consciousness_result['meta_state']['thinking_depth']
        innovation_potential = consciousness_result['meta_state']['innovation_potential']
        
        # Анализируем традиционную классификацию
        confidence = traditional_analysis.confidence
        priority = traditional_analysis.priority
        intent_mode = traditional_analysis.intent_mode
        
        # Определяем режим
        if thinking_depth > 0.8 and innovation_potential > 0.7:
            return "deep_creative"  # Глубокое творческое мышление
        elif thinking_depth > 0.7:
            return "analytical"     # Аналитический режим
        elif innovation_potential > 0.6:
            return "creative"       # Творческий режим
        elif confidence > 0.8 and intent_mode == IntentMode.EXECUTION:
            return "direct_execution"  # Прямое исполнение
        elif intent_mode == IntentMode.DISCUSSION:
            return "consultative"   # Консультативный режим
        else:
            return "standard"       # Стандартный режим
    
    def consciousness_driven_memory_update(self, user_message: str, ai_response: str, 
                                         consciousness_result: Dict[str, Any]) -> str:
        """Обновление памяти с учетом результатов адаптивного сознания"""
        
        # Создаем enhanced semantic analysis для памяти
        enhanced_analysis_data = {
            'request_type': RequestType.CONVERSATION,  # Базовый тип
            'confidence': consciousness_result['result'].get('confidence_score', 0.5),
            'keywords': consciousness_result.get('active_patterns', []),
            'entities': [],
            'priority': 'medium',  # Базовый приоритет
            'consciousness_insights': consciousness_result['meta_state']['meta_insights'],
            'cognitive_patterns': consciousness_result['active_patterns'],
            'innovation_score': consciousness_result['result'].get('innovation_score', 0.0)
        }
        
        # Создаем объект для совместимости с vector_memory
        class EnhancedAnalysis:
            def __init__(self, data):
                for key, value in data.items():
                    setattr(self, key, value)
        
        enhanced_analysis = EnhancedAnalysis(enhanced_analysis_data)
        
        # Добавляем в память с дополнительными тегами
        memory_id = self.vector_memory.add_memory(user_message, ai_response, enhanced_analysis)
        
        # Обновляем статистику
        self.integration_stats['memory_consciousness_syncs'] += 1
        
        logging.info(f"Память обновлена с учетом адаптивного сознания: {memory_id}")
        
        return memory_id
    
    def error_driven_consciousness_adaptation(self, error_feedback: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Адаптация сознания на основе обратной связи об ошибках"""
        
        # Анализируем ошибку через error_predictor
        risk_assessment = self.error_predictor.assess_risk(error_feedback, context, [])
        
        # Подготавливаем данные для сознания
        adaptation_input = {
            'error_feedback': error_feedback,
            'risk_assessment': risk_assessment.__dict__,
            'context': context,
            'adaptation_trigger': 'error_learning'
        }
        
        # Активируем адаптивное обучение сознания
        adaptation_result = self.consciousness.think(adaptation_input, context)
        
        # Сохраняем информацию об адаптации (создаем ErrorEntry)
        from error_learning_system import ErrorEntry
        from datetime import datetime
        
        import uuid
        
        error_entry = ErrorEntry(
            id=str(uuid.uuid4()),
            timestamp=datetime.now(),
            error_type=ErrorType.SEMANTIC_MISUNDERSTANDING,
            severity=ErrorSeverity.MEDIUM,
            user_message=error_feedback,
            ai_response="Система адаптируется...",
            expected_response=None,
            context=context,
            semantic_analysis={},
            correction_applied=False,
            learning_weight=1.0,
            occurrence_count=1,
            last_occurrence=datetime.now(),
            resolution_strategy=None,
            tags=['consciousness_adaptation']
        )
        self.error_tracker.add_error(error_entry)
        
        # Обновляем статистику
        self.integration_stats['error_driven_adaptations'] += 1
        
        adaptation_summary = {
            'adaptation_triggered': True,
            'consciousness_response': adaptation_result,
            'new_cognitive_patterns': len(self.consciousness.cognitive_patterns),
            'adaptation_confidence': adaptation_result['result'].get('confidence_score', 0.0),
            'recommended_actions': adaptation_result['meta_state']['meta_insights']
        }
        
        logging.info(f"Сознание адаптировано на основе ошибки: {adaptation_summary['adaptation_confidence']:.2f}")
        
        return adaptation_summary
    
    def get_consciousness_enhanced_strategy(self, enhanced_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Получение улучшенной стратегии обработки"""
        
        consciousness_result = enhanced_analysis['consciousness_result']
        processing_mode = enhanced_analysis['processing_mode']
        recommendations = enhanced_analysis['adaptive_recommendations']
        
        strategy = {
            'mode': processing_mode,
            'cognitive_patterns': consciousness_result['active_patterns'],
            'thinking_depth': consciousness_result['meta_state']['thinking_depth'],
            'innovation_level': consciousness_result['meta_state']['innovation_potential'],
            'meta_insights': consciousness_result['meta_state']['meta_insights'],
            'processing_recommendations': recommendations,
            'expected_complexity': consciousness_result['meta_state']['processing_complexity'],
            'adaptation_signals': {
                'needs_innovation': consciousness_result['meta_state']['innovation_potential'] > 0.6,
                'needs_deep_thinking': consciousness_result['meta_state']['thinking_depth'] > 0.7,
                'needs_adaptation': consciousness_result['meta_state']['adaptation_need'] > 0.6
            }
        }
        
        return strategy
    
    def save_consciousness_state(self):
        """Сохранение состояния адаптивного сознания"""
        try:
            self.consciousness.save_patterns()
            logging.info("Состояние адаптивного сознания сохранено")
        except Exception as e:
            logging.error(f"Ошибка сохранения состояния сознания: {e}")
    
    def get_integration_stats(self) -> Dict[str, Any]:
        """Получение статистики интеграции"""
        
        consciousness_state = self.consciousness.get_consciousness_state()
        
        return {
            'integration_stats': self.integration_stats,
            'consciousness_state': consciousness_state,
            'total_cognitive_patterns': len(self.consciousness.cognitive_patterns),
            'neural_network_density': consciousness_state['neural_network_density'],
            'most_used_patterns': consciousness_state['most_effective_patterns'][:3],
            'evolution_activity': {
                'mutation_rate': self.consciousness.mutation_rate,
                'adaptation_events': consciousness_state['thinking_metrics']['adaptation_events'],
                'innovation_solutions': consciousness_state['thinking_metrics']['innovative_solutions']
            }
        }


# Дополнительные утилиты для интеграции
def create_consciousness_enhanced_gigachat(gigachat_model):
    """Создание улучшенной версии GigaChat с адаптивным сознанием"""
    
    # Инициализируем интеграцию
    consciousness_integration = ConsciousnessIntegration(
        semantic_analyzer=gigachat_model.semantic_analyzer,
        vector_memory=gigachat_model.vector_memory,
        error_tracker=gigachat_model.error_tracker,
        error_predictor=gigachat_model.error_predictor
    )
    
    # Добавляем интеграцию к модели
    gigachat_model.consciousness_integration = consciousness_integration
    
    # Переопределяем метод генерации с учетом сознания
    original_generate = gigachat_model.generate_response
    
    def consciousness_enhanced_generate(user_message, chat_history: Optional[List[Dict]] = None, kandinsky_service=None):
        """Улучшенная генерация с адаптивным сознанием"""
        
        # Выполняем улучшенный семантический анализ
        enhanced_analysis = consciousness_integration.enhanced_semantic_analysis(user_message, chat_history)
        
        # Получаем стратегию на основе сознания
        processing_strategy = consciousness_integration.get_consciousness_enhanced_strategy(enhanced_analysis)
        
        # Адаптируем обработку на основе рекомендаций сознания
        if processing_strategy['mode'] == 'deep_creative':
            # Активируем расширенное творческое мышление
            logging.info("Активирован режим глубокого творческого мышления")
        elif processing_strategy['mode'] == 'analytical':
            # Активируем аналитический подход
            logging.info("Активирован аналитический режим обработки")
        
        # Выполняем оригинальную генерацию
        ai_response = original_generate(user_message, chat_history, kandinsky_service)
        
        # Обновляем память с учетом сознания
        consciousness_integration.consciousness_driven_memory_update(
            user_message, 
            ai_response, 
            enhanced_analysis['consciousness_result']
        )
        
        # Сохраняем состояние сознания периодически
        if consciousness_integration.integration_stats['consciousness_activations'] % 10 == 0:
            consciousness_integration.save_consciousness_state()
        
        return ai_response
    
    # Заменяем метод
    gigachat_model.generate_response = consciousness_enhanced_generate
    
    logging.info("GigaChat улучшен адаптивным сознанием")
    
    return gigachat_model