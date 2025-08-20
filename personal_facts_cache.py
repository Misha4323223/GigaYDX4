"""
Быстрый кэш персональных фактов по принципу ChatGPT-5
Отдельное хранилище для мгновенного доступа к важной информации пользователя
"""

import json
import os
import re
import logging
from datetime import datetime
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict


@dataclass
class PersonalFact:
    """Персональный факт о пользователе"""
    key: str  # name, brand, location, etc.
    value: str  # Миша, BOOOMERANGS, Тула
    learned_date: str  # когда узнали
    source: str  # откуда узнали
    confidence: float  # уверенность в факте
    last_updated: str  # последнее обновление


class PersonalFactsCache:
    """
    Быстрый кэш персональных фактов по принципу ChatGPT-5
    """
    
    def __init__(self, cache_file='personal_facts_cache.json'):
        self.cache_file = cache_file
        self.facts: Dict[str, PersonalFact] = {}
        self.memory_triggers = {
            'name': [
                r'зови меня ([а-яё]+)',
                r'меня зовут ([а-яё]+)', 
                r'мое имя ([а-яё]+)'
                # Убираем слишком общий паттерн r'я ([а-яё]+)'
            ],
            'brand': [
                r'бренд называется ([а-яё\w\s]+)',
                r'мой бренд ([а-яё\w\s]+)',
                r'наша компания ([а-яё\w\s]+)'
            ],
            'location': [
                r'находимся в ([а-яё\-\s]+)',
                r'живу в ([а-яё\-\s]+)',
                r'из города ([а-яё\-\s]+)'
            ],
            'industry': [
                r'производим ([а-яё\s]+)',
                r'занимаемся ([а-яё\s]+)',
                r'работаем в сфере ([а-яё\s]+)'
            ],
            'role': [
                r'я ([а-яё\s]+) в компании',
                r'моя должность ([а-яё\s]+)',
                r'работаю ([а-яё\s]+)',
                r'по профессии я ([а-яё\s]+)'
            ],
            'workplace': [
                r'работаю в ([а-яё\w\s\.,\-]+)',
                r'работаю на ([а-яё\w\s\.,\-]+)', 
                r'работаю для ([а-яё\w\s\.,\-]+)',
                r'мое место работы ([а-яё\w\s\.,\-]+)',
                r'я из компании ([а-яё\w\s\.,\-]+)',
                r'работаю в компании ([а-яё\w\s\.,\-]+)',
                r'трудоустроен в ([а-яё\w\s\.,\-]+)',
                r'сотрудник ([а-яё\w\s\.,\-]+)'
            ]
        }
        self.load_cache()
    
    def load_cache(self):
        """Загрузка кэша из файла"""
        if os.path.exists(self.cache_file):
            try:
                with open(self.cache_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    for key, fact_data in data.items():
                        self.facts[key] = PersonalFact(**fact_data)
                logging.info(f"Загружено {len(self.facts)} персональных фактов")
            except Exception as e:
                logging.error(f"Ошибка загрузки кэша фактов: {e}")
                self.facts = {}
    
    def save_cache(self):
        """Сохранение кэша в файл"""
        try:
            data = {key: asdict(fact) for key, fact in self.facts.items()}
            with open(self.cache_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            logging.info(f"Сохранено {len(self.facts)} персональных фактов")
        except Exception as e:
            logging.error(f"Ошибка сохранения кэша фактов: {e}")
    
    def extract_facts_from_message(self, user_message: str, bot_response: str = "") -> List[PersonalFact]:
        """
        Извлечение фактов из сообщения по принципу ChatGPT-5
        Использует RegEx паттерны и классификационные правила
        """
        facts = []
        current_time = datetime.now().isoformat()
        
        # Анализируем пользовательское сообщение
        message_lower = user_message.lower()
        
        # Логируем попытку извлечения фактов
        logging.debug(f"Анализируем сообщение для фактов: '{user_message}'")
        
        # Обрабатываем паттерны в порядке приоритета: сначала более специфичные
        priority_order = ['workplace', 'role', 'brand', 'name', 'industry', 'location']
        
        for fact_type in priority_order:
            if fact_type not in self.memory_triggers:
                continue
                
            patterns = self.memory_triggers[fact_type]
            for pattern in patterns:
                match = re.search(pattern, message_lower, re.IGNORECASE)
                if match:
                    value = match.group(1).strip()
                    
                    # Очищаем значение от лишних символов и пробелов
                    value = re.sub(r'\s+', ' ', value).strip()
                    value = re.sub(r'[,.\-]+$', '', value)  # Убираем знаки препинания в конце
                    
                    # Капитализируем только для имен, остальное оставляем как есть
                    if fact_type == 'name':
                        value = value.capitalize()
                    
                    # Проверяем минимальную длину
                    if len(value) < 2:
                        continue
                    
                    logging.info(f"Найден паттерн '{pattern}' для типа '{fact_type}', значение: '{value}'")
                    
                    # Проверяем, не является ли это обновлением существующего факта
                    if fact_type in self.facts:
                        if self.facts[fact_type].value != value:
                            # Обновляем существующий факт
                            old_value = self.facts[fact_type].value
                            self.facts[fact_type].value = value
                            self.facts[fact_type].last_updated = current_time
                            self.facts[fact_type].confidence = min(self.facts[fact_type].confidence + 0.1, 1.0)
                            logging.info(f"Обновлен факт: {fact_type} = '{value}' (было: '{old_value}')")
                    else:
                        # Создаем новый факт
                        fact = PersonalFact(
                            key=fact_type,
                            value=value,
                            learned_date=current_time,
                            source=f"user_message: {user_message[:50]}...",
                            confidence=0.9,
                            last_updated=current_time
                        )
                        facts.append(fact)
                        self.facts[fact_type] = fact
                        logging.info(f"Извлечен новый факт: {fact_type} = '{value}'")
                    
                    break  # Используем только первый подходящий паттерн для типа
        
        # Сохраняем изменения
        if facts:
            self.save_cache()
            logging.info(f"Сохранено {len(facts)} новых фактов")
        else:
            logging.debug("Новые факты не найдены")
        
        return facts
    
    def get_fact(self, key: str) -> Optional[PersonalFact]:
        """Получение конкретного факта"""
        return self.facts.get(key)
    
    def get_all_facts(self) -> Dict[str, PersonalFact]:
        """Получение всех фактов"""
        return self.facts.copy()
    
    def get_facts_context(self, max_length: int = 300) -> str:
        """
        Формирование контекста фактов для промпта по принципу ChatGPT-5
        """
        if not self.facts:
            return "Персональная информация пока не собрана"
        
        context_parts = []
        total_length = 0
        
        # Сортируем факты по важности (confidence) и актуальности
        sorted_facts = sorted(
            self.facts.values(), 
            key=lambda f: (f.confidence, f.last_updated), 
            reverse=True
        )
        
        for fact in sorted_facts:
            fact_text = f"- {self._format_fact_key(fact.key)}: {fact.value}"
            
            if total_length + len(fact_text) <= max_length:
                context_parts.append(fact_text)
                total_length += len(fact_text)
            else:
                break
        
        return "\n".join(context_parts)
    
    def _format_fact_key(self, key: str) -> str:
        """Форматирование ключа факта для отображения"""
        key_translations = {
            'name': 'Имя',
            'brand': 'Бренд/Компания',
            'location': 'Местоположение',
            'industry': 'Сфера деятельности',
            'role': 'Должность',
            'workplace': 'Место работы'
        }
        return key_translations.get(key, key.capitalize())
    
    def update_fact(self, key: str, value: str, source: str = "manual_update"):
        """Обновление факта"""
        current_time = datetime.now().isoformat()
        
        if key in self.facts:
            self.facts[key].value = value
            self.facts[key].last_updated = current_time
            self.facts[key].source = source
        else:
            self.facts[key] = PersonalFact(
                key=key,
                value=value,
                learned_date=current_time,
                source=source,
                confidence=0.9,
                last_updated=current_time
            )
        
        self.save_cache()
        logging.info(f"Обновлен факт: {key} = {value}")
    
    def delete_fact(self, key: str):
        """Удаление факта"""
        if key in self.facts:
            del self.facts[key]
            self.save_cache()
            logging.info(f"Удален факт: {key}")
    
    def clear_all_facts(self):
        """Очистка всех фактов"""
        self.facts.clear()
        self.save_cache()
        logging.info("Все персональные факты очищены")
    
    def is_memory_command(self, message: str) -> bool:
        """Проверка, является ли сообщение командой управления памятью"""
        memory_commands = [
            'запомни',
            'не запоминай',
            'что ты знаешь обо мне',
            'забудь',
            'очисти память'
        ]
        
        message_lower = message.lower()
        return any(cmd in message_lower for cmd in memory_commands)
    
    def handle_memory_command(self, message: str) -> str:
        """Обработка команд управления памятью"""
        message_lower = message.lower()
        
        if 'что ты знаешь обо мне' in message_lower:
            if not self.facts:
                return "Я пока ничего не знаю о вас. Расскажите что-нибудь о себе!"
            
            facts_list = []
            for fact in self.facts.values():
                learned_date = datetime.fromisoformat(fact.learned_date).strftime("%d.%m.%Y")
                facts_list.append(f"• {self._format_fact_key(fact.key)}: {fact.value} (изучено {learned_date})")
            
            return f"Вот что я о вас помню:\n\n" + "\n".join(facts_list)
        
        elif 'очисти память' in message_lower or 'забудь всё' in message_lower:
            self.clear_all_facts()
            return "Вся персональная информация удалена из памяти."
        
        elif 'запомни' in message_lower:
            return "Хорошо, я запомню эту информацию для дальнейших диалогов."
        
        elif 'не запоминай' in message_lower:
            return "Понял, эта информация не будет сохранена."
        
        return ""