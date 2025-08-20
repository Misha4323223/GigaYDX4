"""
Система векторной памяти для долгосрочного хранения пользовательского контекста

Архитектура:
- Векторное представление сообщений и контекста
- Семантический поиск по истории
- Персонализация и адаптация под пользователя
- Долгосрочная память между сессиями
"""

import json
import os
import logging
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional, Tuple
import math
from dataclasses import dataclass, asdict
from personal_facts_cache import PersonalFactsCache


@dataclass
class MemoryEntry:
    """Запись в векторной памяти"""
    id: str
    content: str
    timestamp: datetime
    user_message: str
    bot_response: str
    semantic_type: str
    confidence: float
    keywords: List[str]
    context_tags: List[str]
    importance_score: float
    access_count: int
    last_accessed: datetime
    
    def to_dict(self) -> Dict[str, Any]:
        """Преобразование в словарь для сериализации"""
        data = asdict(self)
        data['timestamp'] = self.timestamp.isoformat()
        data['last_accessed'] = self.last_accessed.isoformat()
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'MemoryEntry':
        """Создание из словаря"""
        data['timestamp'] = datetime.fromisoformat(data['timestamp'])
        data['last_accessed'] = datetime.fromisoformat(data['last_accessed'])
        return cls(**data)


class VectorMemory:
    """Система векторной памяти с семантическим поиском"""
    
    def __init__(self, memory_file: str = "vector_memory.json"):
        """Инициализация системы векторной памяти"""
        self.memory_file = memory_file
        self.memories: List[MemoryEntry] = []
        self.max_memories = 1000  # Максимальное количество записей
        self.decay_factor = 0.95  # Фактор забывания
        
        # **НОВИНКА: Быстрый кэш персональных фактов по принципу ChatGPT-5**
        self.facts_cache = PersonalFactsCache()
        
        # Векторные представления для семантического поиска
        self.semantic_vectors = {}
        
        # Загружаем существующую память
        self.load_memory()
        
        logging.info(f"Векторная память инициализирована. Загружено записей: {len(self.memories)}")
        logging.info(f"Загружено {len(self.facts_cache.facts)} персональных фактов")
    
    def add_memory(self, user_message: str, bot_response: str, semantic_analysis: Any) -> str:
        """Добавление новой записи в память"""
        
        # Генерируем уникальный ID
        memory_id = f"mem_{int(datetime.now().timestamp() * 1000)}"
        
        # Вычисляем важность записи
        importance = self._calculate_importance(user_message, bot_response, semantic_analysis)
        
        # Извлекаем контекстные теги
        context_tags = self._extract_context_tags(user_message, bot_response, semantic_analysis)
        
        # Создаем запись
        memory_entry = MemoryEntry(
            id=memory_id,
            content=f"{user_message} -> {bot_response}",
            timestamp=datetime.now(),
            user_message=user_message,
            bot_response=bot_response,
            semantic_type=semantic_analysis.request_type.value,
            confidence=semantic_analysis.confidence,
            keywords=semantic_analysis.keywords,
            context_tags=context_tags,
            importance_score=importance,
            access_count=0,
            last_accessed=datetime.now()
        )
        
        # **НОВИНКА: Извлекаем персональные факты из сообщения**
        extracted_facts = self.facts_cache.extract_facts_from_message(user_message, bot_response)
        if extracted_facts:
            logging.info(f"Извлечено {len(extracted_facts)} персональных фактов")
        
        # Добавляем в память
        self.memories.append(memory_entry)
        
        # Создаем векторное представление
        self.semantic_vectors[memory_id] = self._vectorize_memory(memory_entry)
        
        # Управляем размером памяти
        self._manage_memory_size()
        
        # Сохраняем память
        self.save_memory()
        
        logging.info(f"Добавлена память: {memory_id} (важность: {importance:.3f})")
        return memory_id
    
    def search_similar(self, query: str, limit: int = 5, min_similarity: float = 0.3) -> List[Tuple[MemoryEntry, float]]:
        """Семантический поиск похожих записей в памяти"""
        
        if not self.memories:
            return []
        
        # Векторизуем запрос
        query_vector = self._vectorize_text(query)
        
        # Вычисляем сходство со всеми записями
        similarities = []
        for memory in self.memories:
            if memory.id in self.semantic_vectors:
                similarity = self._cosine_similarity(query_vector, self.semantic_vectors[memory.id])
                
                # Учитываем фактор забывания
                time_decay = self._calculate_time_decay(memory.timestamp)
                adjusted_similarity = similarity * time_decay * (1 + memory.importance_score)
                
                if adjusted_similarity >= min_similarity:
                    similarities.append((memory, adjusted_similarity))
        
        # Сортируем по сходству и возвращаем топ результатов
        similarities.sort(key=lambda x: x[1], reverse=True)
        
        # Обновляем счетчики доступа
        for memory, _ in similarities[:limit]:
            memory.access_count += 1
            memory.last_accessed = datetime.now()
        
        return similarities[:limit]
    
    def get_user_preferences(self) -> Dict[str, Any]:
        """Извлечение предпочтений пользователя из памяти"""
        preferences = {
            'communication_style': 'neutral',
            'preferred_topics': [],
            'frequent_requests': [],
            'interaction_patterns': {},
            'technical_level': 'intermediate'
        }
        
        if not self.memories:
            return preferences
        
        # Анализируем последние 50 записей для выявления паттернов
        recent_memories = sorted(self.memories, key=lambda x: x.timestamp, reverse=True)[:50]
        
        # Определяем частые темы
        topic_counts = {}
        request_types = {}
        
        for memory in recent_memories:
            # Анализируем тип запросов
            req_type = memory.semantic_type
            request_types[req_type] = request_types.get(req_type, 0) + 1
            
            # Анализируем ключевые слова как темы
            for keyword in memory.keywords:
                if len(keyword) > 3:  # Игнорируем короткие слова
                    topic_counts[keyword] = topic_counts.get(keyword, 0) + 1
        
        # Определяем предпочитаемые темы
        preferences['preferred_topics'] = [
            topic for topic, count in sorted(topic_counts.items(), key=lambda x: x[1], reverse=True)[:5]
        ]
        
        # Определяем частые типы запросов
        preferences['frequent_requests'] = [
            req_type for req_type, count in sorted(request_types.items(), key=lambda x: x[1], reverse=True)[:3]
        ]
        
        # Анализируем стиль общения на основе контекстных тегов
        formal_indicators = sum(1 for m in recent_memories if 'formal' in m.context_tags)
        casual_indicators = sum(1 for m in recent_memories if 'casual' in m.context_tags)
        
        if formal_indicators > casual_indicators * 1.5:
            preferences['communication_style'] = 'formal'
        elif casual_indicators > formal_indicators * 1.5:
            preferences['communication_style'] = 'casual'
        
        return preferences
    
    def get_relevant_context(self, current_query: str, max_context_length: int = 500) -> str:
        """Получение релевантного контекста для текущего запроса"""
        
        # Ищем похожие записи
        similar_memories = self.search_similar(current_query, limit=3, min_similarity=0.3)
        
        if not similar_memories:
            return ""
        
        # Формируем контекст
        context_parts = []
        total_length = 0
        
        for memory, similarity in similar_memories:
            # Форматируем запись с более детальной информацией
            context_part = f"[Контекст: {memory.user_message} -> {memory.bot_response[:150]}{'...' if len(memory.bot_response) > 150 else ''}]"
            
            if total_length + len(context_part) <= max_context_length:
                context_parts.append(context_part)
                total_length += len(context_part)
            else:
                break
        
        return " | ".join(context_parts)
    
    def get_personal_facts(self) -> Dict[str, str]:
        """Извлечение персональных фактов о пользователе"""
        import re
        facts = {}
        
        # Поиск имени пользователя
        for memory in self.memories:
            user_msg = memory.user_message.lower()
            bot_response = memory.bot_response.lower()
            
            # Паттерны для имени
            name_patterns = [
                r'зови меня ([а-яё]+)',
                r'меня зовут ([а-яё]+)',
                r'мое имя ([а-яё]+)',
                r'я ([а-яё]+)',
            ]
            
            for pattern in name_patterns:
                match = re.search(pattern, user_msg, re.IGNORECASE)
                if match:
                    name = match.group(1).capitalize()
                    facts['name'] = name
                    break
            
            # Поиск информации о бренде/компании
            if 'бренд' in user_msg and 'называется' in user_msg:
                # Извлекаем название бренда
                brand_match = re.search(r'называется ([а-яё\w]+)', user_msg, re.IGNORECASE)
                if brand_match:
                    facts['brand'] = brand_match.group(1)
            
            # Поиск местоположения
            if 'находимся в' in user_msg or 'живу в' in user_msg:
                location_match = re.search(r'в ([а-яё\-]+)', user_msg, re.IGNORECASE)
                if location_match:
                    facts['location'] = location_match.group(1)
        
        return facts
    
    def _vectorize_memory(self, memory: MemoryEntry) -> List[float]:
        """Создание векторного представления записи памяти"""
        # Комбинируем все текстовые данные
        combined_text = f"{memory.user_message} {memory.bot_response} {' '.join(memory.keywords)}"
        return self._vectorize_text(combined_text)
    
    def _vectorize_text(self, text: str) -> List[float]:
        """Простая векторизация текста на основе символьных n-грамм"""
        # Нормализуем текст
        text = text.lower().strip()
        
        # Создаем характеристичный вектор на основе:
        # 1. Длина текста
        # 2. Количество слов
        # 3. Символьные биграммы
        # 4. Частота различных типов символов
        
        vector = []
        
        # Базовые характеристики
        vector.append(len(text) / 1000.0)  # Нормализованная длина
        vector.append(len(text.split()) / 100.0)  # Нормализованное количество слов
        
        # Символьная статистика
        if len(text) > 0:
            vector.append(sum(1 for c in text if c.isalpha()) / len(text))  # Доля букв
            vector.append(sum(1 for c in text if c.isdigit()) / len(text))  # Доля цифр
            vector.append(sum(1 for c in text if c.isspace()) / len(text))  # Доля пробелов
            vector.append(text.count('?') / len(text))  # Доля вопросительных знаков
            vector.append(text.count('!') / len(text))  # Доля восклицательных знаков
        else:
            vector.extend([0.0] * 5)
        
        # Символьные биграммы (топ-20 наиболее частых)
        bigram_counts = {}
        for i in range(len(text) - 1):
            bigram = text[i:i+2]
            bigram_counts[bigram] = bigram_counts.get(bigram, 0) + 1
        
        # Топ-20 биграмм
        top_bigrams = sorted(bigram_counts.items(), key=lambda x: x[1], reverse=True)[:20]
        bigram_vector = [count / len(text) for _, count in top_bigrams]
        
        # Дополняем до 20 элементов нулями
        while len(bigram_vector) < 20:
            bigram_vector.append(0.0)
        
        vector.extend(bigram_vector)
        
        return vector
    
    def _cosine_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """Вычисление косинусного сходства между векторами"""
        if len(vec1) != len(vec2):
            return 0.0
        
        dot_product = sum(a * b for a, b in zip(vec1, vec2))
        magnitude1 = math.sqrt(sum(a * a for a in vec1))
        magnitude2 = math.sqrt(sum(b * b for b in vec2))
        
        if magnitude1 == 0.0 or magnitude2 == 0.0:
            return 0.0
        
        return dot_product / (magnitude1 * magnitude2)
    
    def _calculate_importance(self, user_message: str, bot_response: str, semantic_analysis: Any) -> float:
        """Вычисление важности записи"""
        importance = 0.0
        
        # Базовая важность на основе уверенности семантического анализа
        importance += semantic_analysis.confidence * 0.3
        
        # Важность на основе типа запроса
        type_weights = {
            'information_search': 0.8,
            'technical_help': 0.9,
            'image_generation': 0.6,
            'creative_writing': 0.7,
            'conversation': 0.4
        }
        importance += type_weights.get(semantic_analysis.request_type.value, 0.5) * 0.3
        
        # Важность на основе длины взаимодействия
        total_length = len(user_message) + len(bot_response)
        length_factor = min(total_length / 500.0, 1.0)  # Нормализуем к 500 символам
        importance += length_factor * 0.2
        
        # Важность на основе наличия ключевых слов
        if semantic_analysis.keywords:
            importance += min(len(semantic_analysis.keywords) / 10.0, 0.2)
        
        return min(importance, 1.0)  # Ограничиваем максимальным значением 1.0
    
    def _extract_context_tags(self, user_message: str, bot_response: str, semantic_analysis: Any) -> List[str]:
        """Извлечение контекстных тегов из взаимодействия"""
        tags = []
        
        # Добавляем тип запроса как тег
        tags.append(f"type:{semantic_analysis.request_type.value}")
        
        # Анализируем стиль общения
        if any(word in user_message.lower() for word in ['пожалуйста', 'спасибо', 'будьте добры']):
            tags.append('formal')
        if any(word in user_message.lower() for word in ['привет', 'пока', 'круто', 'супер']):
            tags.append('casual')
        
        # Анализируем тематику
        if any(word in user_message.lower() for word in ['код', 'программ', 'разработ', 'функция']):
            tags.append('programming')
        if any(word in user_message.lower() for word in ['изображение', 'рисунок', 'картинка', 'нарисуй']):
            tags.append('visual')
        if any(word in user_message.lower() for word in ['поиск', 'найди', 'информация', 'данные']):
            tags.append('research')
        
        # Добавляем теги на основе уверенности
        if semantic_analysis.confidence > 0.8:
            tags.append('high_confidence')
        elif semantic_analysis.confidence < 0.5:
            tags.append('low_confidence')
        
        return tags
    
    def _calculate_time_decay(self, timestamp: datetime) -> float:
        """Вычисление фактора забывания на основе времени"""
        now = datetime.now()
        days_passed = (now - timestamp).days
        
        # Экспоненциальное затухание: важность уменьшается со временем
        return math.pow(self.decay_factor, days_passed)
    
    def _manage_memory_size(self):
        """Управление размером памяти - удаление старых и неважных записей"""
        if len(self.memories) <= self.max_memories:
            return
        
        # Сортируем по важности с учетом времени и частоты доступа
        def memory_score(memory: MemoryEntry) -> float:
            time_decay = self._calculate_time_decay(memory.timestamp)
            access_boost = 1 + (memory.access_count * 0.1)
            return memory.importance_score * time_decay * access_boost
        
        self.memories.sort(key=memory_score, reverse=True)
        
        # Оставляем только топ записи
        removed_memories = self.memories[self.max_memories:]
        self.memories = self.memories[:self.max_memories]
        
        # Удаляем векторы удаленных записей
        for memory in removed_memories:
            if memory.id in self.semantic_vectors:
                del self.semantic_vectors[memory.id]
        
        logging.info(f"Удалено {len(removed_memories)} старых записей из памяти")
    
    def save_memory(self):
        """Сохранение памяти в файл"""
        try:
            data = {
                'memories': [memory.to_dict() for memory in self.memories],
                'metadata': {
                    'total_memories': len(self.memories),
                    'last_updated': datetime.now().isoformat(),
                    'max_memories': self.max_memories
                }
            }
            
            with open(self.memory_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
                
        except Exception as e:
            logging.error(f"Ошибка при сохранении памяти: {e}")
    
    def load_memory(self):
        """Загрузка памяти из файла"""
        try:
            if not os.path.exists(self.memory_file):
                logging.info("Файл памяти не найден, создается новая память")
                return
            
            with open(self.memory_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Загружаем записи памяти
            self.memories = [MemoryEntry.from_dict(memory_data) for memory_data in data.get('memories', [])]
            
            # Восстанавливаем векторные представления
            for memory in self.memories:
                self.semantic_vectors[memory.id] = self._vectorize_memory(memory)
            
            logging.info(f"Загружено {len(self.memories)} записей из памяти")
            
        except Exception as e:
            logging.error(f"Ошибка при загрузке памяти: {e}")
            self.memories = []
    
    def get_memory_stats(self) -> Dict[str, Any]:
        """Получение статистики памяти"""
        if not self.memories:
            return {'total_memories': 0}
        
        now = datetime.now()
        
        # Статистика по времени
        recent_count = sum(1 for m in self.memories if (now - m.timestamp).days <= 7)
        
        # Статистика по типам
        type_stats = {}
        for memory in self.memories:
            mem_type = memory.semantic_type
            type_stats[mem_type] = type_stats.get(mem_type, 0) + 1
        
        # Статистика по важности
        avg_importance = sum(m.importance_score for m in self.memories) / len(self.memories)
        high_importance_count = sum(1 for m in self.memories if m.importance_score > 0.7)
        
        return {
            'total_memories': len(self.memories),
            'recent_memories': recent_count,
            'type_distribution': type_stats,
            'average_importance': round(avg_importance, 3),
            'high_importance_count': high_importance_count,
            'oldest_memory': min(self.memories, key=lambda x: x.timestamp).timestamp.isoformat(),
            'newest_memory': max(self.memories, key=lambda x: x.timestamp).timestamp.isoformat()
        }