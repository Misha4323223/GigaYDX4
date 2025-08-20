"""
Предиктивная система предупреждения ошибок
Анализирует текущий контекст и предсказывает возможные ошибки
"""

import logging
import math
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
from error_learning_system import ErrorTracker, ErrorType, ErrorSeverity


class RiskLevel(Enum):
    """Уровень риска совершения ошибки"""
    VERY_LOW = "very_low"      # 0.0 - 0.2
    LOW = "low"                # 0.2 - 0.4  
    MEDIUM = "medium"          # 0.4 - 0.6
    HIGH = "high"              # 0.6 - 0.8
    CRITICAL = "critical"      # 0.8 - 1.0


@dataclass
class RiskAssessment:
    """Оценка риска для текущего запроса"""
    overall_risk: float
    risk_level: RiskLevel
    specific_risks: Dict[ErrorType, float]
    warning_triggers: List[str]
    prevention_strategies: List[str]
    confidence: float
    context_factors: Dict[str, float]


class ErrorPredictor:
    """Система предсказания и предотвращения ошибок"""
    
    def __init__(self, error_tracker: ErrorTracker):
        """Инициализация предсказателя ошибок"""
        self.error_tracker = error_tracker
        self.risk_factors = self._initialize_risk_factors()
        self.context_weights = self._initialize_context_weights()
        
        logging.info("Система предсказания ошибок инициализирована")
    
    def _initialize_risk_factors(self) -> Dict[str, Dict[str, float]]:
        """Инициализация факторов риска для разных типов ошибок"""
        return {
            'semantic_misunderstanding': {
                'ambiguous_words': 0.3,
                'complex_sentence': 0.2,
                'multiple_questions': 0.4,
                'context_switch': 0.3,
                'unclear_pronouns': 0.2,
                'technical_terms': 0.15,
                'metaphors': 0.25
            },
            'context_loss': {
                'long_conversation': 0.4,
                'topic_changes': 0.5,
                'time_gaps': 0.3,
                'reference_to_past': 0.6,
                'memory_dependent': 0.5,
                'cross_session_reference': 0.7
            },
            'repetitive_response': {
                'similar_query': 0.8,
                'repeated_keywords': 0.6,
                'cyclical_pattern': 0.7,
                'user_frustration': 0.4,
                'identical_context': 0.9
            },
            'inappropriate_action': {
                'unclear_intent': 0.5,
                'multiple_possible_actions': 0.4,
                'conflicting_signals': 0.6,
                'context_mismatch': 0.5,
                'assumption_required': 0.3
            },
            'factual_error': {
                'outdated_information': 0.4,
                'unverified_claims': 0.5,
                'complex_calculations': 0.3,
                'specialized_domain': 0.2,
                'rapidly_changing_facts': 0.6
            },
            'generation_failure': {
                'complex_requirements': 0.4,
                'conflicting_parameters': 0.5,
                'resource_intensive': 0.3,
                'unclear_specifications': 0.4,
                'technical_limitations': 0.2
            }
        }
    
    def _initialize_context_weights(self) -> Dict[str, float]:
        """Инициализация весов контекстных факторов"""
        return {
            'conversation_length': 0.15,
            'user_frustration_indicators': 0.25,
            'topic_complexity': 0.20,
            'technical_difficulty': 0.15,
            'ambiguity_level': 0.25,
            'historical_error_similarity': 0.30,
            'time_pressure_indicators': 0.10,
            'multi_modal_complexity': 0.15
        }
    
    def assess_risk(self, user_message: str, semantic_analysis: Dict[str, Any], 
                   conversation_history: Optional[List[Dict[str, Any]]] = None) -> RiskAssessment:
        """Комплексная оценка риска для текущего запроса"""
        
        # Получаем контекст ошибок из трекера
        error_context = self.error_tracker.get_error_context_for_query(user_message, semantic_analysis)
        
        # Анализируем различные аспекты риска
        specific_risks = {}
        context_factors = {}
        warning_triggers = []
        
        # 1. Анализ семантических рисков
        semantic_risk = self._assess_semantic_risk(user_message, semantic_analysis)
        specific_risks[ErrorType.SEMANTIC_MISUNDERSTANDING] = semantic_risk['risk']
        if semantic_risk['warnings']:
            warning_triggers.extend(semantic_risk['warnings'])
        
        # 2. Анализ контекстных рисков  
        context_risk = self._assess_context_risk(user_message, conversation_history or [])
        specific_risks[ErrorType.CONTEXT_LOSS] = context_risk['risk']
        context_factors.update(context_risk['factors'])
        
        # 3. Анализ рисков повторения
        repetition_risk = self._assess_repetition_risk(user_message, conversation_history or [], error_context)
        specific_risks[ErrorType.REPETITIVE_RESPONSE] = repetition_risk['risk']
        
        # 4. Анализ рисков неподходящих действий
        action_risk = self._assess_action_risk(user_message, semantic_analysis)
        specific_risks[ErrorType.INAPPROPRIATE_ACTION] = action_risk['risk']
        
        # 5. Анализ фактических рисков
        factual_risk = self._assess_factual_risk(user_message, semantic_analysis)
        specific_risks[ErrorType.FACTUAL_ERROR] = factual_risk['risk']
        
        # 6. Анализ рисков генерации
        generation_risk = self._assess_generation_risk(user_message, semantic_analysis)
        specific_risks[ErrorType.GENERATION_FAILURE] = generation_risk['risk']
        
        # Вычисляем общий риск
        overall_risk = self._calculate_overall_risk(specific_risks, error_context, context_factors)
        
        # Определяем уровень риска
        risk_level = self._determine_risk_level(overall_risk)
        
        # Генерируем стратегии предотвращения
        prevention_strategies = self._generate_prevention_strategies(specific_risks, warning_triggers)
        
        # Вычисляем уверенность в оценке
        confidence = self._calculate_confidence(specific_risks, error_context)
        
        return RiskAssessment(
            overall_risk=overall_risk,
            risk_level=risk_level,
            specific_risks=specific_risks,
            warning_triggers=warning_triggers,
            prevention_strategies=prevention_strategies,
            confidence=confidence,
            context_factors=context_factors
        )
    
    def _assess_semantic_risk(self, user_message: str, semantic_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Оценка риска семантического непонимания"""
        risk = 0.0
        warnings = []
        
        message_lower = user_message.lower()
        
        # Проверяем неоднозначные слова
        ambiguous_indicators = ['это', 'то', 'такое', 'подобное', 'похожее', 'как это']
        ambiguous_count = sum(1 for indicator in ambiguous_indicators if indicator in message_lower)
        if ambiguous_count > 0:
            ambiguous_risk = min(ambiguous_count * 0.15, 0.4)
            risk += ambiguous_risk
            if ambiguous_risk > 0.2:
                warnings.append("Обнаружены неоднозначные ссылки в запросе")
        
        # Проверяем сложность предложения
        sentence_complexity = len(user_message.split()) / 20.0  # Нормализуем к 20 словам
        if sentence_complexity > 1.5:
            complexity_risk = min((sentence_complexity - 1.5) * 0.2, 0.3)
            risk += complexity_risk
            if complexity_risk > 0.15:
                warnings.append("Запрос содержит сложные конструкции")
        
        # Проверяем множественные вопросы
        question_marks = user_message.count('?')
        if question_marks > 1:
            multiple_q_risk = min(question_marks * 0.1, 0.3)
            risk += multiple_q_risk
            warnings.append("Обнаружено несколько вопросов в одном запросе")
        
        # Проверяем технические термины
        technical_indicators = ['api', 'код', 'алгоритм', 'функция', 'переменная', 'класс']
        tech_count = sum(1 for term in technical_indicators if term in message_lower)
        if tech_count > 0:
            tech_risk = min(tech_count * 0.1, 0.2)
            risk += tech_risk
        
        # Учитываем уверенность семантического анализа
        if semantic_analysis.get('confidence', 1.0) < 0.5:
            confidence_risk = (0.5 - semantic_analysis.get('confidence', 0.5)) * 0.6
            risk += confidence_risk
            warnings.append("Низкая уверенность в семантическом анализе")
        
        return {
            'risk': min(risk, 1.0),
            'warnings': warnings
        }
    
    def _assess_context_risk(self, user_message: str, conversation_history: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Оценка риска потери контекста"""
        risk = 0.0
        factors = {}
        
        if not conversation_history:
            return {'risk': 0.0, 'factors': factors}
        
        # Длина разговора
        conv_length = len(conversation_history)
        factors['conversation_length'] = conv_length / 20.0  # Нормализуем
        if conv_length > 15:
            length_risk = min((conv_length - 15) * 0.02, 0.3)
            risk += length_risk
        
        # Ссылки на предыдущие сообщения
        message_lower = user_message.lower()
        reference_indicators = ['выше', 'раньше', 'перед этим', 'в прошлый раз', 'помнишь', 'как я говорил']
        reference_count = sum(1 for ref in reference_indicators if ref in message_lower)
        if reference_count > 0:
            reference_risk = min(reference_count * 0.2, 0.5)
            risk += reference_risk
            factors['past_references'] = reference_count
        
        # Смена темы
        if conv_length > 2:
            last_messages = conversation_history[-3:]
            topic_shifts = self._detect_topic_shifts(last_messages, user_message)
            if topic_shifts > 1:
                shift_risk = min(topic_shifts * 0.15, 0.4)
                risk += shift_risk
                factors['topic_shifts'] = topic_shifts
        
        return {
            'risk': min(risk, 1.0),
            'factors': factors
        }
    
    def _assess_repetition_risk(self, user_message: str, conversation_history: List[Dict[str, Any]], 
                               error_context: Dict[str, Any]) -> Dict[str, Any]:
        """Оценка риска повторяющихся ответов"""
        risk = 0.0
        
        if not conversation_history:
            return {'risk': 0.0}
        
        # Проверяем похожие запросы в истории
        similar_count = 0
        for msg in conversation_history[-10:]:  # Проверяем последние 10 сообщений
            if msg.get('role') == 'user':
                similarity = self._calculate_text_similarity(user_message, msg.get('content', ''))
                if similarity > 0.7:
                    similar_count += 1
        
        if similar_count > 0:
            similarity_risk = min(similar_count * 0.3, 0.8)
            risk += similarity_risk
        
        # Учитываем исторические ошибки повторения
        repetition_errors = [e for e in error_context.get('relevant_errors', []) 
                           if e['error'].error_type == ErrorType.REPETITIVE_RESPONSE]
        if repetition_errors:
            historical_risk = min(len(repetition_errors) * 0.2, 0.5)
            risk += historical_risk
        
        return {'risk': min(risk, 1.0)}
    
    def _assess_action_risk(self, user_message: str, semantic_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Оценка риска неподходящих действий"""
        risk = 0.0
        
        message_lower = user_message.lower()
        
        # Проверяем неясные намерения
        vague_indicators = ['что-то', 'как-то', 'что-нибудь', 'может быть', 'наверное']
        vague_count = sum(1 for indicator in vague_indicators if indicator in message_lower)
        if vague_count > 0:
            vague_risk = min(vague_count * 0.2, 0.4)
            risk += vague_risk
        
        # Проверяем конфликтующие сигналы
        action_words = ['создай', 'найди', 'покажи', 'объясни', 'помоги']
        action_count = sum(1 for action in action_words if action in message_lower)
        if action_count > 2:
            conflict_risk = min((action_count - 2) * 0.15, 0.3)
            risk += conflict_risk
        
        # Учитываем режим намерения из семантического анализа
        intent_mode = semantic_analysis.get('intent_mode')
        if intent_mode == 'hybrid':
            risk += 0.3  # Гибридный режим увеличивает неопределенность
        
        return {'risk': min(risk, 1.0)}
    
    def _assess_factual_risk(self, user_message: str, semantic_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Оценка риска фактических ошибок"""
        risk = 0.0
        
        message_lower = user_message.lower()
        
        # Проверяем запросы актуальной информации
        current_info_indicators = ['сегодня', 'сейчас', 'последние', 'свежие', 'актуальные', 'новости']
        current_count = sum(1 for indicator in current_info_indicators if indicator in message_lower)
        if current_count > 0:
            current_risk = min(current_count * 0.2, 0.4)
            risk += current_risk
        
        # Проверяем числовые данные
        number_indicators = ['цена', 'курс', 'стоимость', 'количество', 'процент', 'статистика']
        number_count = sum(1 for indicator in number_indicators if indicator in message_lower)
        if number_count > 0:
            number_risk = min(number_count * 0.15, 0.3)
            risk += number_risk
        
        # Проверяем специализированные домены
        domain_indicators = ['медицина', 'юриспруденция', 'финансы', 'инвестиции', 'лечение']
        domain_count = sum(1 for domain in domain_indicators if domain in message_lower)
        if domain_count > 0:
            domain_risk = min(domain_count * 0.25, 0.5)
            risk += domain_risk
        
        return {'risk': min(risk, 1.0)}
    
    def _assess_generation_risk(self, user_message: str, semantic_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Оценка риска ошибок генерации"""
        risk = 0.0
        
        # Проверяем запросы на генерацию изображений
        if semantic_analysis.get('request_type') == 'image':
            message_lower = user_message.lower()
            
            # Сложные требования
            complex_indicators = ['детальный', 'сложный', 'многоуровневый', 'с множеством', 'очень подробный']
            complex_count = sum(1 for indicator in complex_indicators if indicator in message_lower)
            if complex_count > 0:
                complex_risk = min(complex_count * 0.2, 0.4)
                risk += complex_risk
            
            # Конфликтующие параметры
            conflict_indicators = ['одновременно', 'и... и...', 'но также', 'противоположный']
            conflict_count = sum(1 for indicator in conflict_indicators if indicator in message_lower)
            if conflict_count > 0:
                conflict_risk = min(conflict_count * 0.3, 0.5)
                risk += conflict_risk
        
        return {'risk': min(risk, 1.0)}
    
    def _calculate_text_similarity(self, text1: str, text2: str) -> float:
        """Вычисление схожести текстов"""
        words1 = set(text1.lower().split())
        words2 = set(text2.lower().split())
        
        if not words1 or not words2:
            return 0.0
        
        intersection = len(words1 & words2)
        union = len(words1 | words2)
        
        return intersection / union if union > 0 else 0.0
    
    def _detect_topic_shifts(self, recent_messages: List[Dict[str, Any]], current_message: str) -> int:
        """Определение смены темы в разговоре"""
        if len(recent_messages) < 2:
            return 0
        
        shifts = 0
        current_words = set(current_message.lower().split())
        
        for i, msg in enumerate(recent_messages):
            if msg.get('role') == 'user':
                msg_words = set(msg.get('content', '').lower().split())
                similarity = len(current_words & msg_words) / len(current_words | msg_words) if current_words | msg_words else 0
                if similarity < 0.3:  # Низкая схожесть указывает на смену темы
                    shifts += 1
        
        return shifts
    
    def _calculate_overall_risk(self, specific_risks: Dict[ErrorType, float], 
                               error_context: Dict[str, Any], context_factors: Dict[str, float]) -> float:
        """Вычисление общего уровня риска"""
        
        # Базовый риск из специфических рисков
        base_risk = sum(specific_risks.values()) / len(specific_risks)
        
        # Учитываем исторические ошибки
        historical_risk = error_context.get('risk_score', 0.0)
        
        # Учитываем контекстные факторы
        context_risk = sum(context_factors.values()) / len(context_factors) if context_factors else 0.0
        
        # Взвешенное среднее
        overall_risk = (base_risk * 0.5 + historical_risk * 0.3 + context_risk * 0.2)
        
        return min(overall_risk, 1.0)
    
    def _determine_risk_level(self, overall_risk: float) -> RiskLevel:
        """Определение уровня риска"""
        if overall_risk >= 0.8:
            return RiskLevel.CRITICAL
        elif overall_risk >= 0.6:
            return RiskLevel.HIGH
        elif overall_risk >= 0.4:
            return RiskLevel.MEDIUM
        elif overall_risk >= 0.2:
            return RiskLevel.LOW
        else:
            return RiskLevel.VERY_LOW
    
    def _generate_prevention_strategies(self, specific_risks: Dict[ErrorType, float], 
                                       warning_triggers: List[str]) -> List[str]:
        """Генерация стратегий предотвращения ошибок"""
        strategies = []
        
        # Стратегии на основе типов рисков
        for error_type, risk in specific_risks.items():
            if risk > 0.4:  # Значимый риск
                if error_type == ErrorType.SEMANTIC_MISUNDERSTANDING:
                    strategies.append("Переформулируй понимание запроса перед ответом")
                elif error_type == ErrorType.CONTEXT_LOSS:
                    strategies.append("Обязательно проверь контекст предыдущих сообщений")
                elif error_type == ErrorType.REPETITIVE_RESPONSE:
                    strategies.append("Убедись, что не повторяешь предыдущие ответы")
                elif error_type == ErrorType.INAPPROPRIATE_ACTION:
                    strategies.append("Уточни намерения пользователя перед действием")
                elif error_type == ErrorType.FACTUAL_ERROR:
                    strategies.append("Проверь актуальность информации через поиск")
                elif error_type == ErrorType.GENERATION_FAILURE:
                    strategies.append("Упрости параметры генерации если запрос сложный")
        
        # Общие стратегии на основе предупреждений
        if warning_triggers:
            strategies.append("Проявляй особую осторожность из-за обнаруженных факторов риска")
        
        return list(set(strategies))  # Убираем дубликаты
    
    def _calculate_confidence(self, specific_risks: Dict[ErrorType, float], 
                             error_context: Dict[str, Any]) -> float:
        """Вычисление уверенности в оценке риска"""
        
        # Базовая уверенность
        base_confidence = 0.7
        
        # Увеличиваем уверенность если есть исторические данные
        if error_context.get('relevant_errors'):
            historical_boost = min(len(error_context['relevant_errors']) * 0.1, 0.2)
            base_confidence += historical_boost
        
        # Уменьшаем уверенность при высокой неопределенности
        risk_variance = max(specific_risks.values()) - min(specific_risks.values())
        if risk_variance > 0.5:
            base_confidence -= 0.1
        
        return min(max(base_confidence, 0.3), 1.0)
    
    def generate_proactive_warning(self, risk_assessment: RiskAssessment) -> Optional[str]:
        """Генерация проактивного предупреждения на основе оценки риска"""
        
        if risk_assessment.risk_level in [RiskLevel.HIGH, RiskLevel.CRITICAL]:
            warning_parts = []
            
            # Основное предупреждение
            if risk_assessment.risk_level == RiskLevel.CRITICAL:
                warning_parts.append("⚠️ КРИТИЧЕСКИЙ РИСК ОШИБКИ")
            else:
                warning_parts.append("⚠️ ВЫСОКИЙ РИСК ОШИБКИ")
            
            # Конкретные риски
            high_risks = [error_type.value for error_type, risk in risk_assessment.specific_risks.items() if risk > 0.5]
            if high_risks:
                warning_parts.append(f"Обнаружены риски: {', '.join(high_risks)}")
            
            # Предложения по предотвращению
            if risk_assessment.prevention_strategies:
                warning_parts.append("Рекомендации:")
                warning_parts.extend([f"• {strategy}" for strategy in risk_assessment.prevention_strategies[:3]])
            
            return "\n".join(warning_parts)
        
        return None