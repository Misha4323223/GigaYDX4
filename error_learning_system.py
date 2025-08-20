"""
Система обучения на ошибках для AI-чата
Отслеживает, анализирует и предотвращает повторение ошибок
"""

import json
import os
import logging
import hashlib
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, asdict
from enum import Enum
import math


class ErrorType(Enum):
    """Типы ошибок в системе"""
    SEMANTIC_MISUNDERSTANDING = "semantic_misunderstanding"  # Неправильно понял запрос
    CONTEXT_LOSS = "context_loss"                           # Потерял контекст разговора
    REPETITIVE_RESPONSE = "repetitive_response"             # Повторяющиеся ответы
    INAPPROPRIATE_ACTION = "inappropriate_action"           # Неподходящее действие для контекста
    FACTUAL_ERROR = "factual_error"                        # Фактическая ошибка
    GENERATION_FAILURE = "generation_failure"              # Ошибка генерации (изображения, текста)
    SEARCH_IRRELEVANCE = "search_irrelevance"              # Нерелевантные результаты поиска
    MEMORY_INCONSISTENCY = "memory_inconsistency"          # Противоречие с сохраненной информацией
    TONE_MISMATCH = "tone_mismatch"                        # Неподходящий тон ответа
    EXECUTION_ERROR = "execution_error"                    # Ошибка выполнения команды


class ErrorSeverity(Enum):
    """Серьезность ошибки"""
    CRITICAL = "critical"    # Критическая ошибка, требует немедленного внимания
    HIGH = "high"           # Высокая важность
    MEDIUM = "medium"       # Средняя важность
    LOW = "low"            # Низкая важность


@dataclass
class ErrorEntry:
    """Запись об ошибке в системе"""
    id: str
    timestamp: datetime
    error_type: ErrorType
    severity: ErrorSeverity
    user_message: str
    ai_response: str
    expected_response: Optional[str]
    context: Dict[str, Any]
    semantic_analysis: Dict[str, Any]
    correction_applied: bool
    learning_weight: float
    occurrence_count: int
    last_occurrence: datetime
    resolution_strategy: Optional[str]
    tags: List[str]
    
    def to_dict(self) -> Dict[str, Any]:
        """Преобразование в словарь для сериализации"""
        data = asdict(self)
        data['timestamp'] = self.timestamp.isoformat()
        data['last_occurrence'] = self.last_occurrence.isoformat()
        data['error_type'] = self.error_type.value
        data['severity'] = self.severity.value
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ErrorEntry':
        """Создание из словаря"""
        data['timestamp'] = datetime.fromisoformat(data['timestamp'])
        data['last_occurrence'] = datetime.fromisoformat(data['last_occurrence'])
        data['error_type'] = ErrorType(data['error_type'])
        data['severity'] = ErrorSeverity(data['severity'])
        return cls(**data)


class ErrorTracker:
    """Система отслеживания и каталогизации ошибок"""
    
    def __init__(self, error_file: str = "error_memory.json"):
        """Инициализация системы отслеживания ошибок"""
        self.error_file = error_file
        self.errors: List[ErrorEntry] = []
        self.max_errors = 500  # Максимальное количество записей об ошибках
        self.error_patterns = {}  # Паттерны ошибок для быстрого поиска
        
        # Загружаем существующие ошибки
        self.load_errors()
        
        # Инициализируем паттерны ошибок
        self._initialize_error_patterns()
        
        logging.info(f"Система отслеживания ошибок инициализирована. Загружено записей: {len(self.errors)}")
    
    def _initialize_error_patterns(self):
        """Инициализация паттернов для разных типов ошибок"""
        self.error_patterns = {
            ErrorType.SEMANTIC_MISUNDERSTANDING: {
                'indicators': [
                    'это не то что я имел в виду',
                    'ты меня неправильно понял',
                    'я не об этом спрашивал',
                    'совсем не то',
                    'неправильно понял вопрос'
                ],
                'context_keywords': ['смысл', 'значение', 'понимание', 'интерпретация']
            },
            ErrorType.REPETITIVE_RESPONSE: {
                'indicators': [
                    'ты уже это говорил',
                    'повторяешься',
                    'то же самое',
                    'одно и то же',
                    'уже слышал'
                ],
                'context_keywords': ['повтор', 'снова', 'опять', 'еще раз']
            },
            ErrorType.INAPPROPRIATE_ACTION: {
                'indicators': [
                    'не нужно было',
                    'не просил это делать',
                    'зачем ты это сделал',
                    'неподходящее действие',
                    'не то действие'
                ],
                'context_keywords': ['действие', 'команда', 'выполнение', 'операция']
            },
            ErrorType.FACTUAL_ERROR: {
                'indicators': [
                    'это неправда',
                    'ошибочная информация',
                    'неверные факты',
                    'это неточно',
                    'проверь информацию'
                ],
                'context_keywords': ['факт', 'информация', 'данные', 'правда']
            },
            ErrorType.CONTEXT_LOSS: {
                'indicators': [
                    'ты забыл о чем мы говорили',
                    'потерял нить разговора',
                    'не помнишь контекст',
                    'забыл предыдущее сообщение'
                ],
                'context_keywords': ['контекст', 'память', 'история', 'предыдущий']
            }
        }
    
    def detect_error_from_feedback(self, user_message: str, ai_response: str, 
                                  user_feedback: str, semantic_analysis: Dict[str, Any]) -> Optional[ErrorEntry]:
        """Автоматическое обнаружение ошибки на основе обратной связи пользователя"""
        
        # Нормализуем feedback для анализа
        feedback_lower = user_feedback.lower()
        
        # Определяем тип ошибки на основе паттернов
        detected_error_type = None
        max_confidence = 0
        
        for error_type, patterns in self.error_patterns.items():
            confidence = 0
            
            # Проверяем индикаторы ошибки
            for indicator in patterns['indicators']:
                if indicator in feedback_lower:
                    confidence += 0.3
            
            # Проверяем контекстные ключевые слова
            for keyword in patterns['context_keywords']:
                if keyword in feedback_lower:
                    confidence += 0.1
            
            if confidence > max_confidence:
                max_confidence = confidence
                detected_error_type = error_type
        
        # Если уверенность достаточная, создаем запись об ошибке
        if max_confidence > 0.2 and detected_error_type:
            severity = self._determine_severity(max_confidence, user_feedback)
            
            error_entry = ErrorEntry(
                id=self._generate_error_id(user_message, ai_response),
                timestamp=datetime.now(),
                error_type=detected_error_type,
                severity=severity,
                user_message=user_message,
                ai_response=ai_response,
                expected_response=None,  # Пользователь может предоставить позже
                context={
                    'user_feedback': user_feedback,
                    'confidence': max_confidence,
                    'semantic_analysis': semantic_analysis
                },
                semantic_analysis=semantic_analysis,
                correction_applied=False,
                learning_weight=max_confidence,
                occurrence_count=1,
                last_occurrence=datetime.now(),
                resolution_strategy=None,
                tags=self._extract_tags(user_message, ai_response, user_feedback)
            )
            
            return error_entry
        
        return None
    
    def add_error(self, error_entry: ErrorEntry) -> str:
        """Добавление новой записи об ошибке"""
        
        # Проверяем, не существует ли уже похожая ошибка
        existing_error = self._find_similar_error(error_entry)
        
        if existing_error:
            # Обновляем существующую ошибку
            existing_error.occurrence_count += 1
            existing_error.last_occurrence = datetime.now()
            existing_error.learning_weight *= 1.1  # Увеличиваем вес при повторении
            logging.info(f"Обновлена существующая ошибка: {existing_error.id} (повторений: {existing_error.occurrence_count})")
            error_id = existing_error.id
        else:
            # Добавляем новую ошибку
            self.errors.append(error_entry)
            logging.info(f"Добавлена новая ошибка: {error_entry.id} (тип: {error_entry.error_type.value})")
            error_id = error_entry.id
        
        # Ограничиваем количество ошибок
        if len(self.errors) > self.max_errors:
            # Удаляем самые старые и менее важные ошибки
            self.errors.sort(key=lambda x: (x.learning_weight, x.last_occurrence), reverse=True)
            self.errors = self.errors[:self.max_errors]
        
        # Сохраняем изменения
        self.save_errors()
        
        return error_id
    
    def _find_similar_error(self, new_error: ErrorEntry) -> Optional[ErrorEntry]:
        """Поиск похожей ошибки в базе"""
        
        for existing_error in self.errors:
            # Проверяем схожесть по типу ошибки и контексту
            if (existing_error.error_type == new_error.error_type and
                self._calculate_text_similarity(existing_error.user_message, new_error.user_message) > 0.7):
                return existing_error
        
        return None
    
    def _calculate_text_similarity(self, text1: str, text2: str) -> float:
        """Вычисление схожести текстов (упрощенная версия)"""
        words1 = set(text1.lower().split())
        words2 = set(text2.lower().split())
        
        if not words1 or not words2:
            return 0.0
        
        intersection = len(words1 & words2)
        union = len(words1 | words2)
        
        return intersection / union if union > 0 else 0.0
    
    def _generate_error_id(self, user_message: str, ai_response: str) -> str:
        """Генерация уникального ID для ошибки"""
        content = f"{user_message}_{ai_response}_{datetime.now().isoformat()}"
        return f"err_{hashlib.md5(content.encode()).hexdigest()[:12]}"
    
    def _determine_severity(self, confidence: float, feedback: str) -> ErrorSeverity:
        """Определение серьезности ошибки"""
        feedback_lower = feedback.lower()
        
        # Критические индикаторы
        critical_words = ['серьезно', 'критично', 'важно', 'проблема', 'неприемлемо']
        high_words = ['плохо', 'неправильно', 'ошибка', 'неточно']
        
        for word in critical_words:
            if word in feedback_lower:
                return ErrorSeverity.CRITICAL
        
        for word in high_words:
            if word in feedback_lower:
                return ErrorSeverity.HIGH
        
        # На основе уверенности
        if confidence > 0.8:
            return ErrorSeverity.HIGH
        elif confidence > 0.5:
            return ErrorSeverity.MEDIUM
        else:
            return ErrorSeverity.LOW
    
    def _extract_tags(self, user_message: str, ai_response: str, feedback: str) -> List[str]:
        """Извлечение тегов для категоризации ошибки"""
        tags = []
        
        # Анализируем длину сообщений
        if len(user_message) > 200:
            tags.append("long_query")
        if len(ai_response) > 500:
            tags.append("long_response")
        
        # Анализируем содержание
        content = f"{user_message} {ai_response} {feedback}".lower()
        
        if any(word in content for word in ['изображение', 'картинка', 'рисунок', 'фото']):
            tags.append("image_related")
        if any(word in content for word in ['поиск', 'найди', 'информация']):
            tags.append("search_related")
        if any(word in content for word in ['память', 'помнишь', 'контекст']):
            tags.append("memory_related")
        
        return tags
    
    def get_error_context_for_query(self, user_message: str, semantic_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Получение контекста ошибок для текущего запроса"""
        
        relevant_errors = []
        risk_score = 0.0
        
        # Ищем релевантные ошибки
        for error in self.errors:
            similarity = self._calculate_text_similarity(error.user_message, user_message)
            
            if similarity > 0.3:  # Порог релевантности
                error_weight = similarity * error.learning_weight * (error.occurrence_count / 10)
                relevant_errors.append({
                    'error': error,
                    'similarity': similarity,
                    'weight': error_weight
                })
                risk_score += error_weight
        
        # Сортируем по важности
        relevant_errors.sort(key=lambda x: x['weight'], reverse=True)
        
        return {
            'relevant_errors': relevant_errors[:5],  # Топ-5 релевантных ошибок
            'risk_score': min(risk_score, 1.0),  # Нормализуем до 1.0
            'high_risk_patterns': [e['error'].error_type.value for e in relevant_errors if e['weight'] > 0.5],
            'recommendations': self._generate_recommendations(relevant_errors)
        }
    
    def _generate_recommendations(self, relevant_errors: List[Dict]) -> List[str]:
        """Генерация рекомендаций на основе релевантных ошибок"""
        recommendations = []
        
        error_types = [e['error'].error_type for e in relevant_errors]
        
        if ErrorType.SEMANTIC_MISUNDERSTANDING in error_types:
            recommendations.append("Тщательно проанализируй запрос пользователя перед ответом")
        
        if ErrorType.REPETITIVE_RESPONSE in error_types:
            recommendations.append("Проверь, не повторяешь ли ты предыдущие ответы")
        
        if ErrorType.CONTEXT_LOSS in error_types:
            recommendations.append("Обязательно учти контекст предыдущих сообщений")
        
        if ErrorType.INAPPROPRIATE_ACTION in error_types:
            recommendations.append("Убедись, что выбранное действие соответствует запросу")
        
        return recommendations
    
    def load_errors(self):
        """Загрузка ошибок из файла"""
        if os.path.exists(self.error_file):
            try:
                with open(self.error_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                self.errors = [ErrorEntry.from_dict(error_data) for error_data in data.get('errors', [])]
                logging.info(f"Загружено {len(self.errors)} записей об ошибках")
                
            except Exception as e:
                logging.error(f"Ошибка при загрузке файла ошибок: {str(e)}")
                self.errors = []
    
    def save_errors(self):
        """Сохранение ошибок в файл"""
        try:
            data = {
                'errors': [error.to_dict() for error in self.errors],
                'last_updated': datetime.now().isoformat()
            }
            
            with open(self.error_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
        except Exception as e:
            logging.error(f"Ошибка при сохранении файла ошибок: {str(e)}")
    
    def get_error_statistics(self) -> Dict[str, Any]:
        """Получение статистики по ошибкам"""
        if not self.errors:
            return {'total_errors': 0}
        
        # Группировка по типам
        type_counts = {}
        severity_counts = {}
        
        for error in self.errors:
            error_type = error.error_type.value
            severity = error.severity.value
            
            type_counts[error_type] = type_counts.get(error_type, 0) + error.occurrence_count
            severity_counts[severity] = severity_counts.get(severity, 0) + error.occurrence_count
        
        # Самые частые ошибки
        most_frequent = sorted(self.errors, key=lambda x: x.occurrence_count, reverse=True)[:5]
        
        return {
            'total_errors': len(self.errors),
            'total_occurrences': sum(e.occurrence_count for e in self.errors),
            'type_distribution': type_counts,
            'severity_distribution': severity_counts,
            'most_frequent_errors': [
                {
                    'type': e.error_type.value,
                    'count': e.occurrence_count,
                    'last_seen': e.last_occurrence.isoformat()
                }
                for e in most_frequent
            ],
            'recent_errors': len([e for e in self.errors if e.last_occurrence > datetime.now() - timedelta(days=1)])
        }