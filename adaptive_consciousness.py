"""
Адаптивная архитектура сознания - Самомодифицирующийся AI

Архитектура:
- Метакогнитивный слой: самоанализ процессов мышления
- Динамические паттерны: создание новых способов понимания
- Эволюционные алгоритмы: развитие когнитивных стратегий
- Метапластичность: адаптивная реконфигурация связей
"""

import json
import logging
import random
import math
import os
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Tuple, Callable
from dataclasses import dataclass, asdict
from enum import Enum
import hashlib
import copy


class CognitionType(Enum):
    """Типы когнитивных процессов"""
    PATTERN_RECOGNITION = "pattern_recognition"    # Распознавание паттернов
    SEMANTIC_FUSION = "semantic_fusion"           # Слияние смыслов
    CREATIVE_SYNTHESIS = "creative_synthesis"     # Творческий синтез
    LOGICAL_DEDUCTION = "logical_deduction"       # Логическая дедукция
    INTUITIVE_LEAP = "intuitive_leap"            # Интуитивный скачок
    META_ANALYSIS = "meta_analysis"               # Мета-анализ
    ADAPTIVE_LEARNING = "adaptive_learning"       # Адаптивное обучение


class EvolutionStrategy(Enum):
    """Стратегии эволюции"""
    MUTATION = "mutation"          # Мутация существующих паттернов
    CROSSOVER = "crossover"        # Скрещивание успешных паттернов
    SELECTION = "selection"        # Естественный отбор
    INNOVATION = "innovation"      # Инновационное развитие
    ADAPTATION = "adaptation"      # Адаптация к новым условиям


@dataclass
class CognitivePattern:
    """Когнитивный паттерн - базовая единица мышления"""
    id: str
    name: str
    pattern_type: CognitionType
    logic_code: str                # Код логики паттерна
    effectiveness_score: float     # Эффективность (0.0 - 1.0)
    usage_count: int              # Количество использований
    success_rate: float           # Процент успешных применений
    creation_time: datetime
    last_modified: datetime
    mutation_history: List[str]   # История мутаций
    parent_patterns: List[str]    # Родительские паттерны
    neural_weights: Dict[str, float]  # Веса связей с другими паттернами
    context_affinity: Dict[str, float]  # Близость к контекстам
    
    def to_dict(self) -> Dict[str, Any]:
        """Преобразование в словарь"""
        data = asdict(self)
        data['creation_time'] = self.creation_time.isoformat()
        data['last_modified'] = self.last_modified.isoformat()
        data['pattern_type'] = self.pattern_type.value
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'CognitivePattern':
        """Создание из словаря"""
        data['creation_time'] = datetime.fromisoformat(data['creation_time'])
        data['last_modified'] = datetime.fromisoformat(data['last_modified'])
        data['pattern_type'] = CognitionType(data['pattern_type'])
        return cls(**data)


@dataclass
class MetaCognitionState:
    """Состояние метакогнитивного анализа"""
    thinking_depth: float         # Глубина размышления (0.0 - 1.0)
    pattern_coherence: float      # Согласованность паттернов
    innovation_potential: float   # Потенциал для инноваций
    adaptation_need: float        # Потребность в адаптации
    processing_complexity: float  # Сложность обработки
    confidence_level: float       # Уверенность в решении
    meta_insights: List[str]      # Мета-инсайты о собственном мышлении


class AdaptiveConsciousness:
    """Система адаптивной архитектуры сознания"""
    
    def __init__(self, patterns_file: str = "cognitive_patterns.json"):
        """Инициализация адаптивного сознания"""
        self.patterns_file = patterns_file
        self.cognitive_patterns: Dict[str, CognitivePattern] = {}
        self.neural_network: Dict[str, Dict[str, float]] = {}  # Связи между паттернами
        self.meta_state = MetaCognitionState(0.5, 0.5, 0.5, 0.5, 0.5, 0.5, [])
        
        # Параметры эволюции
        self.mutation_rate = 0.1        # Вероятность мутации
        self.crossover_rate = 0.3       # Вероятность скрещивания
        self.selection_pressure = 0.7   # Давление отбора
        self.max_patterns = 100         # Максимальное количество паттернов
        
        # Метрики самоанализа
        self.thinking_metrics = {
            'total_thoughts': 0,
            'successful_patterns': 0,
            'failed_patterns': 0,
            'innovative_solutions': 0,
            'adaptation_events': 0
        }
        
        # Загружаем существующие паттерны
        self.load_patterns()
        
        # Если паттернов нет, создаем базовые
        if not self.cognitive_patterns:
            self._initialize_base_patterns()
        
        logging.info(f"Адаптивное сознание инициализировано. Загружено паттернов: {len(self.cognitive_patterns)}")
    
    def _initialize_base_patterns(self):
        """Инициализация базовых когнитивных паттернов"""
        base_patterns = [
            {
                'name': 'Контекстуальный анализ',
                'type': CognitionType.PATTERN_RECOGNITION,
                'logic': 'context_analysis_v1',
                'description': 'Анализ контекста запроса для выбора стратегии'
            },
            {
                'name': 'Семантическое слияние',
                'type': CognitionType.SEMANTIC_FUSION,
                'logic': 'semantic_fusion_v1',
                'description': 'Объединение семантических элементов в целостное понимание'
            },
            {
                'name': 'Творческий синтез',
                'type': CognitionType.CREATIVE_SYNTHESIS,
                'logic': 'creative_synthesis_v1',
                'description': 'Создание новых идей на основе существующих знаний'
            },
            {
                'name': 'Логическая дедукция',
                'type': CognitionType.LOGICAL_DEDUCTION,
                'logic': 'logical_deduction_v1',
                'description': 'Пошаговый логический анализ и выведение заключений'
            },
            {
                'name': 'Интуитивный скачок',
                'type': CognitionType.INTUITIVE_LEAP,
                'logic': 'intuitive_leap_v1',
                'description': 'Интуитивное понимание без явных логических шагов'
            }
        ]
        
        for pattern_data in base_patterns:
            pattern_id = self._generate_pattern_id(pattern_data['name'])
            pattern = CognitivePattern(
                id=pattern_id,
                name=pattern_data['name'],
                pattern_type=pattern_data['type'],
                logic_code=pattern_data['logic'],
                effectiveness_score=0.5,  # Начальная эффективность
                usage_count=0,
                success_rate=0.0,
                creation_time=datetime.now(),
                last_modified=datetime.now(),
                mutation_history=[],
                parent_patterns=[],
                neural_weights={},
                context_affinity={}
            )
            self.cognitive_patterns[pattern_id] = pattern
        
        # Создаем начальные нейронные связи
        self._initialize_neural_network()
        
        logging.info(f"Инициализировано {len(base_patterns)} базовых когнитивных паттернов")
    
    def _initialize_neural_network(self):
        """Инициализация нейронной сети связей между паттернами"""
        pattern_ids = list(self.cognitive_patterns.keys())
        
        for pattern_id in pattern_ids:
            self.neural_network[pattern_id] = {}
            for other_id in pattern_ids:
                if pattern_id != other_id:
                    # Начальные случайные веса связей
                    weight = random.uniform(0.1, 0.5)
                    self.neural_network[pattern_id][other_id] = weight
    
    def think(self, input_data: Dict[str, Any], context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Основной процесс мышления с метакогнитивным анализом"""
        
        # Обновляем метрики
        self.thinking_metrics['total_thoughts'] += 1
        
        # ЭТАП 1: Метакогнитивный анализ входных данных
        meta_analysis = self._perform_meta_analysis(input_data, context or {})
        
        # ЭТАП 2: Выбор активных когнитивных паттернов
        active_patterns = self._select_patterns(input_data, context or {}, meta_analysis)
        
        # ЭТАП 3: Применение паттернов с нейронным взаимодействием
        thinking_result = self._apply_patterns(active_patterns, input_data, context or {})
        
        # ЭТАП 4: Оценка эффективности и обучение
        self._evaluate_and_learn(active_patterns, thinking_result, input_data)
        
        # ЭТАП 5: Эволюционная адаптация (периодически)
        if self.thinking_metrics['total_thoughts'] % 10 == 0:
            self._evolve_patterns()
        
        # ЭТАП 6: Обновление нейронных связей
        self._update_neural_network(active_patterns, thinking_result)
        
        return {
            'result': thinking_result,
            'meta_state': asdict(self.meta_state),
            'active_patterns': [p.name for p in active_patterns],
            'innovation_detected': thinking_result.get('innovation_score', 0) > 0.7
        }
    
    def _perform_meta_analysis(self, input_data: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """Метакогнитивный анализ - размышление о размышлении"""
        
        # Анализируем сложность задачи
        complexity_indicators = [
            len(str(input_data)),  # Объем данных
            len(input_data.keys()) if isinstance(input_data, dict) else 1,  # Количество аспектов
            self._estimate_semantic_complexity(input_data),  # Семантическая сложность
        ]
        
        complexity = sum(complexity_indicators) / len(complexity_indicators) / 100.0
        complexity = min(complexity, 1.0)
        
        # Анализируем потребность в инновациях
        innovation_need = self._assess_innovation_need(input_data, context)
        
        # Анализируем потребность в адаптации
        adaptation_need = self._assess_adaptation_need(input_data, context)
        
        # Обновляем мета-состояние
        self.meta_state.thinking_depth = min(complexity * 1.2, 1.0)
        self.meta_state.innovation_potential = innovation_need
        self.meta_state.adaptation_need = adaptation_need
        self.meta_state.processing_complexity = complexity
        
        # Генерируем мета-инсайты
        insights = []
        if complexity > 0.7:
            insights.append("Высокая сложность задачи - активируем глубокий анализ")
        if innovation_need > 0.6:
            insights.append("Обнаружена потребность в инновационном подходе")
        if adaptation_need > 0.6:
            insights.append("Требуется адаптация существующих паттернов")
        
        self.meta_state.meta_insights = insights
        
        return {
            'complexity': complexity,
            'innovation_need': innovation_need,
            'adaptation_need': adaptation_need,
            'insights': insights
        }
    
    def _estimate_semantic_complexity(self, data: Any) -> float:
        """Оценка семантической сложности данных"""
        if isinstance(data, str):
            # Подсчитываем уникальные слова, вопросительные конструкции, etc.
            words = data.lower().split()
            unique_words = len(set(words))
            question_markers = sum(1 for w in words if w in ['что', 'как', 'где', 'когда', 'почему', 'зачем'])
            return (unique_words + question_markers * 2) / 10.0
        elif isinstance(data, dict):
            return sum(self._estimate_semantic_complexity(v) for v in data.values()) / len(data)
        else:
            return 0.1
    
    def _assess_innovation_need(self, input_data: Dict[str, Any], context: Dict[str, Any]) -> float:
        """Оценка потребности в инновационном подходе"""
        
        # Проверяем, сталкивались ли мы с похожими задачами
        similar_experiences = 0
        for pattern in self.cognitive_patterns.values():
            if pattern.usage_count > 0:
                # Простая эвристика схожести на основе контекста
                if context and pattern.context_affinity:
                    similarity = self._calculate_context_similarity(context, pattern.context_affinity)
                    if similarity > 0.5:
                        similar_experiences += 1
        
        # Чем меньше опыта, тем больше нужно инноваций
        innovation_factor = 1.0 - (similar_experiences / max(len(self.cognitive_patterns), 1))
        return max(0.1, min(innovation_factor, 0.9))
    
    def _assess_adaptation_need(self, input_data: Dict[str, Any], context: Dict[str, Any]) -> float:
        """Оценка потребности в адаптации"""
        
        # Анализируем эффективность последних применений паттернов
        recent_effectiveness = []
        for pattern in self.cognitive_patterns.values():
            if pattern.usage_count > 0:
                recent_effectiveness.append(pattern.effectiveness_score)
        
        if recent_effectiveness:
            avg_effectiveness = sum(recent_effectiveness) / len(recent_effectiveness)
            # Если эффективность низкая, нужна адаптация
            adaptation_need = 1.0 - avg_effectiveness
        else:
            adaptation_need = 0.5  # Средняя потребность при отсутствии данных
        
        return max(0.1, min(adaptation_need, 0.9))
    
    def _calculate_context_similarity(self, context1: Dict[str, Any], context2: Dict[str, float]) -> float:
        """Расчет схожести контекстов"""
        if not context1 or not context2:
            return 0.0
        
        # Простая мера схожести на основе общих ключей
        common_keys = set(context1.keys()) & set(context2.keys())
        if not common_keys:
            return 0.0
        
        similarity_scores = []
        for key in common_keys:
            if isinstance(context1[key], str) and key in context2:
                # Простая текстовая схожесть
                similarity = len(set(context1[key].lower().split()) & 
                               set(str(context2[key]).lower().split())) / \
                            max(len(context1[key].split()), 1)
                similarity_scores.append(similarity)
        
        return sum(similarity_scores) / len(similarity_scores) if similarity_scores else 0.0
    
    def _select_patterns(self, input_data: Dict[str, Any], context: Optional[Dict[str, Any]], 
                        meta_analysis: Dict[str, Any]) -> List[CognitivePattern]:
        """Выбор активных когнитивных паттернов для обработки"""
        
        # 🧠 НОВОЕ: Проверяем режим фокусированного продолжения
        is_continuation = input_data.get('is_continuation', False)
        
        if is_continuation:
            # При продолжении темы приоритет контекстуальным паттернам
            context_patterns = []
            for pattern in self.cognitive_patterns.values():
                if pattern.pattern_type in [CognitionType.PATTERN_RECOGNITION, CognitionType.SEMANTIC_FUSION]:
                    context_patterns.append(pattern)
            
            # Сортируем по эффективности и берем лучшие
            context_patterns.sort(key=lambda p: p.effectiveness_score, reverse=True)
            selected_patterns = context_patterns[:2]
            
            logging.info(f"🧠 Фокусированное продолжение: выбраны паттерны {[p.name for p in selected_patterns]}")
            return selected_patterns
        
        # Обычная логика выбора паттернов
        pattern_scores = {}
        
        for pattern_id, pattern in self.cognitive_patterns.items():
            score = 0.0
            
            # Базовая эффективность паттерна
            score += pattern.effectiveness_score * 0.4
            
            # Соответствие сложности задачи
            complexity_match = 1.0 - abs(meta_analysis['complexity'] - 
                                        (pattern.usage_count / max(self.thinking_metrics['total_thoughts'], 1)))
            score += complexity_match * 0.2
            
            # Потребность в инновациях vs консервативность паттерна
            if meta_analysis['innovation_need'] > 0.6:
                innovation_bonus = len(pattern.mutation_history) / 10.0  # Больше мутаций = больше инноваций
                score += innovation_bonus * 0.2
            
            # Контекстуальная близость
            if context and pattern.context_affinity:
                context_score = self._calculate_context_similarity(context, pattern.context_affinity)
                score += context_score * 0.2
            
            pattern_scores[pattern_id] = score
        
        # Выбираем топ-3 паттерна с учетом разнообразия
        sorted_patterns = sorted(pattern_scores.items(), key=lambda x: x[1], reverse=True)
        
        selected_patterns = []
        selected_types = set()
        
        for pattern_id, score in sorted_patterns:
            pattern = self.cognitive_patterns[pattern_id]
            
            # Обеспечиваем разнообразие типов
            if len(selected_patterns) < 3 and (pattern.pattern_type not in selected_types or len(selected_patterns) == 0):
                selected_patterns.append(pattern)
                selected_types.add(pattern.pattern_type)
        
        logging.info(f"Выбраны паттерны: {[p.name for p in selected_patterns]}")
        return selected_patterns
    
    def _apply_patterns(self, patterns: List[CognitivePattern], input_data: Dict[str, Any], 
                       context: Dict[str, Any]) -> Dict[str, Any]:
        """Применение когнитивных паттернов с нейронным взаимодействием"""
        
        results = {}
        pattern_outputs = {}
        
        # Применяем каждый паттерн
        for pattern in patterns:
            try:
                # Симуляция применения паттерна (в реальной реализации здесь был бы исполняемый код)
                pattern_result = self._execute_pattern_logic(pattern, input_data, context)
                pattern_outputs[pattern.id] = pattern_result
                
                # Обновляем статистику использования
                pattern.usage_count += 1
                pattern.last_modified = datetime.now()
                
                logging.info(f"Применен паттерн '{pattern.name}': {pattern_result.get('summary', 'выполнен')}")
                
            except Exception as e:
                logging.error(f"Ошибка при применении паттерна {pattern.name}: {str(e)}")
                pattern_outputs[pattern.id] = {'error': str(e), 'success': False}
        
        # Нейронное взаимодействие - объединяем результаты с учетом связей
        synthesized_result = self._neural_synthesis(patterns, pattern_outputs)
        
        return synthesized_result
    
    def _execute_pattern_logic(self, pattern: CognitivePattern, input_data: Dict[str, Any], 
                              context: Dict[str, Any]) -> Dict[str, Any]:
        """Выполнение логики когнитивного паттерна"""
        
        # Это упрощенная симуляция. В реальной реализации здесь была бы
        # интерпретация или выполнение реального кода паттерна
        
        if pattern.pattern_type == CognitionType.PATTERN_RECOGNITION:
            return self._pattern_recognition_logic(input_data, context)
        elif pattern.pattern_type == CognitionType.SEMANTIC_FUSION:
            return self._semantic_fusion_logic(input_data, context)
        elif pattern.pattern_type == CognitionType.CREATIVE_SYNTHESIS:
            return self._creative_synthesis_logic(input_data, context)
        elif pattern.pattern_type == CognitionType.LOGICAL_DEDUCTION:
            return self._logical_deduction_logic(input_data, context)
        elif pattern.pattern_type == CognitionType.INTUITIVE_LEAP:
            return self._intuitive_leap_logic(input_data, context)
        else:
            return {'result': 'unknown_pattern_type', 'success': False}
    
    def _pattern_recognition_logic(self, input_data: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """Логика распознавания паттернов"""
        return {
            'recognized_patterns': ['context_analysis', 'intent_detection'],
            'confidence': 0.8,
            'summary': 'Распознаны контекстуальные паттерны',
            'success': True
        }
    
    def _semantic_fusion_logic(self, input_data: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """Логика семантического слияния"""
        return {
            'fused_concepts': ['meaning_integration', 'context_synthesis'],
            'coherence_score': 0.7,
            'summary': 'Выполнено семантическое слияние концепций',
            'success': True
        }
    
    def _creative_synthesis_logic(self, input_data: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """Логика творческого синтеза"""
        return {
            'creative_ideas': ['novel_approach', 'innovative_solution'],
            'originality_score': 0.6,
            'summary': 'Сгенерированы творческие решения',
            'success': True
        }
    
    def _logical_deduction_logic(self, input_data: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """Логика логической дедукции"""
        return {
            'logical_steps': ['premise_analysis', 'inference', 'conclusion'],
            'certainty_level': 0.9,
            'summary': 'Выполнена логическая дедукция',
            'success': True
        }
    
    def _intuitive_leap_logic(self, input_data: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """Логика интуитивного скачка"""
        return {
            'intuitive_insights': ['hidden_connection', 'emergent_pattern'],
            'inspiration_level': 0.5,
            'summary': 'Совершен интуитивный скачок понимания',
            'success': True
        }
    
    def _neural_synthesis(self, patterns: List[CognitivePattern], 
                         pattern_outputs: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
        """Нейронный синтез результатов паттернов"""
        
        # Объединяем результаты с учетом нейронных весов
        synthesis_result = {
            'integrated_output': {},
            'confidence_score': 0.0,
            'innovation_score': 0.0,
            'coherence_score': 0.0,
            'contributing_patterns': []
        }
        
        total_weight = 0.0
        weighted_confidence = 0.0
        
        for pattern in patterns:
            pattern_id = pattern.id
            if pattern_id in pattern_outputs and pattern_outputs[pattern_id].get('success', False):
                
                # Вычисляем вес паттерна на основе нейронных связей
                pattern_weight = pattern.effectiveness_score
                
                # Учитываем взаимодействие с другими активными паттернами
                for other_pattern in patterns:
                    if other_pattern.id != pattern_id and pattern_id in self.neural_network:
                        if other_pattern.id in self.neural_network[pattern_id]:
                            connection_strength = self.neural_network[pattern_id][other_pattern.id]
                            pattern_weight += connection_strength * 0.1
                
                # Добавляем в синтез
                pattern_output = pattern_outputs[pattern_id]
                synthesis_result['contributing_patterns'].append({
                    'name': pattern.name,
                    'weight': pattern_weight,
                    'output': pattern_output
                })
                
                # Обновляем агрегированные метрики
                if 'confidence' in pattern_output:
                    weighted_confidence += pattern_output['confidence'] * pattern_weight
                    total_weight += pattern_weight
                
                # Подсчет инновационности
                if 'originality_score' in pattern_output:
                    synthesis_result['innovation_score'] += pattern_output['originality_score'] * pattern_weight
                elif 'inspiration_level' in pattern_output:
                    synthesis_result['innovation_score'] += pattern_output['inspiration_level'] * pattern_weight
        
        # Нормализуем результаты
        if total_weight > 0:
            synthesis_result['confidence_score'] = weighted_confidence / total_weight
            synthesis_result['innovation_score'] = min(synthesis_result['innovation_score'] / total_weight, 1.0)
        
        # Оценка когерентности
        synthesis_result['coherence_score'] = self._calculate_coherence(patterns, pattern_outputs)
        
        # Итоговое решение
        synthesis_result['final_decision'] = self._make_final_decision(synthesis_result)
        
        return synthesis_result
    
    def _calculate_coherence(self, patterns: List[CognitivePattern], 
                           pattern_outputs: Dict[str, Dict[str, Any]]) -> float:
        """Расчет когерентности между результатами паттернов"""
        
        if len(patterns) < 2:
            return 1.0
        
        coherence_scores = []
        
        # Сравниваем выходы паттернов попарно
        for i, pattern1 in enumerate(patterns):
            for j, pattern2 in enumerate(patterns[i+1:], i+1):
                if pattern1.id in pattern_outputs and pattern2.id in pattern_outputs:
                    output1 = pattern_outputs[pattern1.id]
                    output2 = pattern_outputs[pattern2.id]
                    
                    # Простая мера согласованности результатов
                    agreement = 0.5  # Базовое значение
                    
                    if output1.get('success') == output2.get('success'):
                        agreement += 0.3
                    
                    if abs(output1.get('confidence', 0.5) - output2.get('confidence', 0.5)) < 0.3:
                        agreement += 0.2
                    
                    coherence_scores.append(agreement)
        
        return sum(coherence_scores) / len(coherence_scores) if coherence_scores else 0.5
    
    def _make_final_decision(self, synthesis_result: Dict[str, Any]) -> Dict[str, Any]:
        """Принятие итогового решения на основе синтеза"""
        
        decision = {
            'action': 'synthesized_response',
            'confidence': synthesis_result['confidence_score'],
            'innovation_level': synthesis_result['innovation_score'],
            'reasoning': []
        }
        
        # Анализируем вклад каждого паттерна
        for pattern_contrib in synthesis_result['contributing_patterns']:
            if pattern_contrib['weight'] > 0.3:  # Значимый вклад
                decision['reasoning'].append(f"Учтен {pattern_contrib['name']} с весом {pattern_contrib['weight']:.2f}")
        
        # Определяем уровень уверенности в решении
        if synthesis_result['confidence_score'] > 0.8:
            decision['certainty'] = 'high'
        elif synthesis_result['confidence_score'] > 0.5:
            decision['certainty'] = 'medium'
        else:
            decision['certainty'] = 'low'
        
        return decision
    
    def _evaluate_and_learn(self, patterns: List[CognitivePattern], result: Dict[str, Any], 
                           input_data: Dict[str, Any]):
        """Оценка эффективности и обучение"""
        
        # Оценка успешности применения паттернов
        overall_success = result.get('confidence_score', 0.0)
        
        for pattern in patterns:
            # Обновляем эффективность паттерна
            old_score = pattern.effectiveness_score
            learning_rate = 0.1
            
            # Экспоненциальное скользящее среднее
            pattern.effectiveness_score = old_score * (1 - learning_rate) + overall_success * learning_rate
            
            # Обновляем статистику успеха
            if overall_success > 0.5:
                success_count = pattern.usage_count * pattern.success_rate + 1
                pattern.success_rate = success_count / pattern.usage_count
                self.thinking_metrics['successful_patterns'] += 1
            else:
                success_count = pattern.usage_count * pattern.success_rate
                pattern.success_rate = success_count / pattern.usage_count
                self.thinking_metrics['failed_patterns'] += 1
        
        # Обновляем контекстуальную близость
        self._update_context_affinity(patterns, input_data, overall_success)
    
    def _update_context_affinity(self, patterns: List[CognitivePattern], 
                                input_data: Dict[str, Any], success_score: float):
        """Обновление контекстуальной близости паттернов"""
        
        if not isinstance(input_data, dict):
            return
        
        for pattern in patterns:
            # Извлекаем ключевые слова из входных данных
            context_keywords = []
            for key, value in input_data.items():
                if isinstance(value, str):
                    context_keywords.extend(value.lower().split())
                elif isinstance(value, list):
                    for item in value:
                        if isinstance(item, str):
                            context_keywords.extend(item.lower().split())
            
            # Обновляем близость к контекстным элементам
            for keyword in set(context_keywords):
                if keyword not in pattern.context_affinity:
                    pattern.context_affinity[keyword] = 0.0
                
                # Усиливаем связь при успехе, ослабляем при неудаче
                adjustment = 0.1 if success_score > 0.5 else -0.05
                pattern.context_affinity[keyword] += adjustment
                pattern.context_affinity[keyword] = max(0.0, min(1.0, pattern.context_affinity[keyword]))
    
    def _evolve_patterns(self):
        """Эволюционная адаптация когнитивных паттернов"""
        
        if len(self.cognitive_patterns) < 2:
            return
        
        evolution_occurred = False
        
        # Селекция: удаляем неэффективные паттерны
        if len(self.cognitive_patterns) >= self.max_patterns:
            patterns_by_effectiveness = sorted(
                self.cognitive_patterns.values(), 
                key=lambda p: p.effectiveness_score
            )
            worst_pattern = patterns_by_effectiveness[0]
            if worst_pattern.effectiveness_score < 0.2:
                del self.cognitive_patterns[worst_pattern.id]
                if worst_pattern.id in self.neural_network:
                    del self.neural_network[worst_pattern.id]
                logging.info(f"Удален неэффективный паттерн: {worst_pattern.name}")
                evolution_occurred = True
        
        # Мутация: изменяем существующие паттерны
        for pattern in list(self.cognitive_patterns.values()):
            if random.random() < self.mutation_rate:
                self._mutate_pattern(pattern)
                evolution_occurred = True
        
        # Скрещивание: создаем новые паттерны из успешных
        if random.random() < self.crossover_rate and len(self.cognitive_patterns) < self.max_patterns:
            successful_patterns = [p for p in self.cognitive_patterns.values() if p.effectiveness_score > 0.6]
            if len(successful_patterns) >= 2:
                parent1, parent2 = random.sample(successful_patterns, 2)
                child_pattern = self._crossover_patterns(parent1, parent2)
                if child_pattern:
                    self.cognitive_patterns[child_pattern.id] = child_pattern
                    evolution_occurred = True
        
        if evolution_occurred:
            self.thinking_metrics['adaptation_events'] += 1
            logging.info("Выполнена эволюционная адаптация когнитивных паттернов")
    
    def _mutate_pattern(self, pattern: CognitivePattern):
        """Мутация когнитивного паттерна"""
        
        mutation_types = ['logic_modification', 'weight_adjustment', 'context_shift']
        mutation_type = random.choice(mutation_types)
        
        if mutation_type == 'logic_modification':
            # Модификация логики (в упрощенном виде)
            version_number = len(pattern.mutation_history) + 1
            pattern.logic_code = f"{pattern.logic_code.split('_v')[0]}_v{version_number}"
            pattern.mutation_history.append(f"logic_mod_{datetime.now().isoformat()}")
            
        elif mutation_type == 'weight_adjustment':
            # Случайное изменение нейронных весов
            for connected_pattern_id in pattern.neural_weights:
                adjustment = random.uniform(-0.1, 0.1)
                pattern.neural_weights[connected_pattern_id] += adjustment
                pattern.neural_weights[connected_pattern_id] = max(0.0, min(1.0, pattern.neural_weights[connected_pattern_id]))
            
        elif mutation_type == 'context_shift':
            # Сдвиг контекстуальной близости
            for context_key in pattern.context_affinity:
                adjustment = random.uniform(-0.05, 0.05)
                pattern.context_affinity[context_key] += adjustment
                pattern.context_affinity[context_key] = max(0.0, min(1.0, pattern.context_affinity[context_key]))
        
        pattern.last_modified = datetime.now()
        logging.info(f"Мутация паттерна '{pattern.name}': {mutation_type}")
    
    def _crossover_patterns(self, parent1: CognitivePattern, parent2: CognitivePattern) -> Optional[CognitivePattern]:
        """Скрещивание двух когнитивных паттернов"""
        
        try:
            # Создаем гибридный паттерн
            child_id = self._generate_pattern_id(f"Hybrid_{parent1.name}_{parent2.name}")
            
            child = CognitivePattern(
                id=child_id,
                name=f"Hybrid-{parent1.name}-{parent2.name}",
                pattern_type=parent1.pattern_type,  # Наследуем тип от первого родителя
                logic_code=f"hybrid_{parent1.logic_code}_{parent2.logic_code}",
                effectiveness_score=(parent1.effectiveness_score + parent2.effectiveness_score) / 2,
                usage_count=0,
                success_rate=0.0,
                creation_time=datetime.now(),
                last_modified=datetime.now(),
                mutation_history=[f"crossover_{datetime.now().isoformat()}"],
                parent_patterns=[parent1.id, parent2.id],
                neural_weights={},
                context_affinity={}
            )
            
            # Комбинируем нейронные веса
            all_connections = set(parent1.neural_weights.keys()) | set(parent2.neural_weights.keys())
            for connection in all_connections:
                weight1 = parent1.neural_weights.get(connection, 0.0)
                weight2 = parent2.neural_weights.get(connection, 0.0)
                child.neural_weights[connection] = (weight1 + weight2) / 2
            
            # Комбинируем контекстуальную близость
            all_contexts = set(parent1.context_affinity.keys()) | set(parent2.context_affinity.keys())
            for context in all_contexts:
                affinity1 = parent1.context_affinity.get(context, 0.0)
                affinity2 = parent2.context_affinity.get(context, 0.0)
                child.context_affinity[context] = (affinity1 + affinity2) / 2
            
            logging.info(f"Создан гибридный паттерн: {child.name}")
            return child
            
        except Exception as e:
            logging.error(f"Ошибка при скрещивании паттернов: {str(e)}")
            return None
    
    def _update_neural_network(self, active_patterns: List[CognitivePattern], result: Dict[str, Any]):
        """Обновление нейронной сети связей между паттернами"""
        
        success_score = result.get('confidence_score', 0.5)
        learning_rate = 0.05
        
        # Обновляем связи между активными паттернами
        for i, pattern1 in enumerate(active_patterns):
            for pattern2 in active_patterns[i+1:]:
                # Усиливаем связи между успешно взаимодействующими паттернами
                if pattern1.id in self.neural_network and pattern2.id in self.neural_network[pattern1.id]:
                    current_weight = self.neural_network[pattern1.id][pattern2.id]
                    adjustment = learning_rate * (success_score - 0.5)  # Положительное при успехе > 0.5
                    new_weight = current_weight + adjustment
                    self.neural_network[pattern1.id][pattern2.id] = max(0.0, min(1.0, new_weight))
                
                # Симметричная связь
                if pattern2.id in self.neural_network and pattern1.id in self.neural_network[pattern2.id]:
                    current_weight = self.neural_network[pattern2.id][pattern1.id]
                    adjustment = learning_rate * (success_score - 0.5)
                    new_weight = current_weight + adjustment
                    self.neural_network[pattern2.id][pattern1.id] = max(0.0, min(1.0, new_weight))
    
    def _generate_pattern_id(self, name: str) -> str:
        """Генерация уникального ID для паттерна"""
        return hashlib.md5(f"{name}_{datetime.now().isoformat()}".encode()).hexdigest()[:12]
    
    def get_consciousness_state(self) -> Dict[str, Any]:
        """Получение текущего состояния сознания"""
        return {
            'meta_state': asdict(self.meta_state),
            'pattern_count': len(self.cognitive_patterns),
            'thinking_metrics': self.thinking_metrics,
            'most_effective_patterns': [
                {
                    'name': p.name,
                    'effectiveness': p.effectiveness_score,
                    'usage_count': p.usage_count
                }
                for p in sorted(self.cognitive_patterns.values(), 
                              key=lambda x: x.effectiveness_score, reverse=True)[:5]
            ],
            'neural_network_density': self._calculate_network_density(),
            'evolution_parameters': {
                'mutation_rate': self.mutation_rate,
                'crossover_rate': self.crossover_rate,
                'selection_pressure': self.selection_pressure
            }
        }
    
    def _calculate_network_density(self) -> float:
        """Расчет плотности нейронной сети"""
        if not self.neural_network:
            return 0.0
        
        total_possible_connections = len(self.cognitive_patterns) * (len(self.cognitive_patterns) - 1)
        if total_possible_connections == 0:
            return 0.0
        
        active_connections = 0
        for pattern_id in self.neural_network:
            for target_id in self.neural_network[pattern_id]:
                if self.neural_network[pattern_id][target_id] > 0.1:  # Значимая связь
                    active_connections += 1
        
        return active_connections / total_possible_connections
    
    def load_patterns(self):
        """Загрузка когнитивных паттернов из файла"""
        try:
            if os.path.exists(self.patterns_file):
                with open(self.patterns_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    
                    # Загружаем паттерны
                    if 'patterns' in data:
                        for pattern_data in data['patterns']:
                            pattern = CognitivePattern.from_dict(pattern_data)
                            self.cognitive_patterns[pattern.id] = pattern
                    
                    # Загружаем нейронную сеть
                    if 'neural_network' in data:
                        self.neural_network = data['neural_network']
                    
                    # Загружаем метрики
                    if 'thinking_metrics' in data:
                        self.thinking_metrics.update(data['thinking_metrics'])
                        
                logging.info(f"Загружено {len(self.cognitive_patterns)} когнитивных паттернов")
        except Exception as e:
            logging.error(f"Ошибка при загрузке паттернов: {str(e)}")
    
    def save_patterns(self):
        """Сохранение когнитивных паттернов в файл"""
        try:
            data = {
                'patterns': [pattern.to_dict() for pattern in self.cognitive_patterns.values()],
                'neural_network': self.neural_network,
                'thinking_metrics': self.thinking_metrics,
                'timestamp': datetime.now().isoformat()
            }
            
            with open(self.patterns_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
                
            logging.info(f"Сохранено {len(self.cognitive_patterns)} когнитивных паттернов")
        except Exception as e:
            logging.error(f"Ошибка при сохранении паттернов: {str(e)}")