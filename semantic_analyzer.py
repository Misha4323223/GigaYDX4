import logging
import re
import math
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
from enum import Enum
from collections import Counter


class RequestType(Enum):
    """Типы запросов пользователя"""
    INFORMATION_SEARCH = "information_search"  # Поиск актуальной информации
    IMAGE = "image"                           # Работа с изображениями (генерация/обсуждение)
    CONVERSATION = "conversation"              # Обычный разговор
    CREATIVE_WRITING = "creative_writing"      # Творческое письмо
    TECHNICAL_HELP = "technical_help"          # Техническая помощь
    ERROR_LEARNING = "error_learning"          # Обратная связь об ошибках и обучение
    MIXED = "mixed"                           # Смешанный запрос


class IntentMode(Enum):
    """Режим намерения пользователя"""
    DISCUSSION = "discussion"  # Обсуждение, планирование, консультация
    EXECUTION = "execution"    # Прямое исполнение, действие
    HYBRID = "hybrid"         # Смешанный режим - требует уточнения


class Priority(Enum):
    """Приоритет обработки запроса"""
    HIGH = "high"      # Требует немедленного внимания
    MEDIUM = "medium"  # Стандартный приоритет
    LOW = "low"       # Может подождать


@dataclass
class SemanticAnalysis:
    """Результат семантического анализа запроса"""
    request_type: RequestType
    priority: Priority
    confidence: float
    entities: List[str]
    keywords: List[str]
    intent: str
    context_relevance: float
    suggested_strategy: str
    system_prompt_adaptation: str
    intent_mode: 'IntentMode'  # Режим намерения: обсуждение/исполнение/гибрид
    intent_confidence: float   # Уверенность в определении режима намерения


class SemanticAnalyzer:
    """Семантический анализатор запросов пользователя"""
    
    def __init__(self):
        """Инициализация анализатора"""
        self._setup_patterns()
        self._setup_semantic_signatures()
        self._setup_stop_words()
        self._setup_continuation_detection()
        self.last_topic_context = None  # Контекст последней темы
        logging.info("Семантический анализатор инициализирован")
    
    def _setup_stop_words(self):
        """Настройка стоп-слов для русского языка"""
        self.stop_words = {
            'и', 'в', 'на', 'с', 'по', 'для', 'от', 'до', 'при', 'о', 'об', 
            'что', 'как', 'когда', 'где', 'почему', 'а', 'но', 'или', 'да', 
            'нет', 'не', 'ни', 'то', 'так', 'это', 'тот', 'весь', 'свой',
            'мой', 'твой', 'наш', 'ваш', 'его', 'её', 'их', 'который',
            'же', 'бы', 'ли', 'уже', 'еще', 'только', 'даже', 'будет',
            'была', 'было', 'были', 'есть', 'быть', 'иметь', 'мочь'
        }
    
    def _setup_continuation_detection(self):
        """Настройка детектора продолжения темы"""
        self.continuation_phrases = {
            # Прямые указания на продолжение
            'как ещё', 'что ещё', 'ещё что', 'что дальше', 'дальше что',
            'расскажи больше', 'расскажи подробнее', 'подробнее', 'углубимся',
            'развей тему', 'продолжи', 'продолжай', 'дальше', 'далее',
            
            # Уточняющие вопросы
            'как именно', 'что конкретно', 'какие именно', 'в каком смысле',
            'объясни подробнее', 'приведи примеры', 'можешь привести примеры',
            
            # Запросы на развитие
            'развернуто', 'детально', 'более детально', 'можно подробнее',
            'хочу узнать больше', 'интересно узнать', 'хочется понять',
            
            # Короткие продолжения
            'и?', 'да?', 'ну и?', 'дальше?', 'что дальше?', 'и что?'
        }
        
        self.new_topic_indicators = {
            # Переключение на новую тему
            'кстати', 'между прочим', 'а вообще', 'кроме того', 'также',
            'другой вопрос', 'новая тема', 'смена темы', 'теперь о',
            'поговорим о', 'расскажи о', 'что насчет', 'как насчет'
        }
    
    def _setup_patterns(self):
        """Настройка паттернов для распознавания типов запросов"""
        self.patterns = {
            RequestType.INFORMATION_SEARCH: [
                r'что такое|расскажи о|расскажи про|информация о|данные о',
                r'последние новости|свежие новости|актуальная информация|что нового',
                r'курс|цена|стоимость|котировки|биржа|валюта',
                r'погода|прогноз|температура|климат',
                r'определение|объясни|как работает|что значит',
                r'последняя версия|новая версия|обновление|выпуск|релиз',
                r'когда|где|почему|зачем|сколько|какой|какая|какие',
                r'статистика|рейтинг|сравнение|анализ|исследование',
                r'найди|поищи|узнай|ищи|посмотри|проверь',
                # Паттерны для поиска актуальной информации
                r'свежая информация|актуальные данные|сегодняшние новости',
                r'что происходит|текущая ситуация|на данный момент',
                r'последние события|недавние новости|за сегодня|за вчера',
                r'современные данные|обновленная информация|fresh|latest',
                r'научные статьи|исследования|публикации|papers',
                r'техническая документация|api|руководство|tutorial',
                r'социальные сети|обсуждения|мнения|отзывы|reddit|twitter'
            ],
            RequestType.IMAGE: [
                r'нарисуй|создай изображение|сгенерируй изображение|создай картинку',
                r'покажи как выглядит|визуализируй|изобрази',
                r'/generate|/image|/draw',
                r'хочу увидеть|покажи фото|создай рисунок',
                r'как будет выглядеть|какой стиль|что думаешь о|посоветуй для изображения'
            ],
            RequestType.CREATIVE_WRITING: [
                r'напиши стих|сочини|придумай историю|создай рассказ',
                r'напиши пост|создай контент|придумай слоган',
                r'переведи|перефразируй|улучши текст'
            ],
            RequestType.TECHNICAL_HELP: [
                r'как настроить|как установить|как исправить|ошибка',
                r'код|программирование|алгоритм|debug',
                r'помоги с|объясни код|проверь код'
            ],
            RequestType.ERROR_LEARNING: [
                r'это неправильно|неправильно понял|ошибся|это не то',
                r'ты забыл|потерял контекст|не помнишь|не учел',
                r'повторяешься|уже говорил|то же самое|одно и то же',
                r'не нужно было|зачем ты|неподходящее действие',
                r'неточная информация|неверные данные|проверь факты',
                r'исправь ошибку|поправь|не так|по-другому'
            ]
        }
        
        # **Этап 2: Универсальные паттерны DISCUSSION vs EXECUTION**
        self.discussion_patterns = {
            'question_starters': ['как', 'что', 'какой', 'какая', 'какие', 'где', 'когда', 'почему'],
            'consultation_words': ['посоветуй', 'предложи', 'помоги выбрать', 'что думаешь', 'стоит ли'],
            'planning_indicators': ['планирую', 'собираюсь', 'думаю о том', 'хочу обсудить', 'перед тем как'],
            'comparison_words': ['лучше', 'хуже', 'сравни', 'варианты', 'альтернативы', 'или'],
            'uncertainty_markers': ['не уверен', 'сомневаюсь', 'может быть', 'возможно', 'наверное'],
            'multiple_options': ['варианты', 'несколько вариантов', 'разные варианты', 'дай варианты', 'покажи варианты', '5 вариантов', '3 варианта', 'различные', 'разные идеи', r'\d+ вариант', r'дай \d+', r'покажи \d+', r'предложи \d+']
        }
        
        self.execution_patterns = {
            'imperative_commands': ['сделай', 'создай', 'найди', 'покажи', 'напиши', 'исправь', 'нарисуй', 'сгенерируй'],
            'direct_requests': ['нужно', 'требуется', 'мне нужен', 'дай конкретно', 'дай готовое'],
            'immediate_actions': ['сейчас', 'немедленно', 'прямо сейчас', 'быстро', 'срочно'],
            'certainty_markers': ['точно', 'определенно', 'уверен', 'конкретно', 'именно'],
            'single_result': ['один', 'одно', 'единственный', 'конкретный результат', 'готовый результат']
        }
    
    def _setup_semantic_signatures(self):
        """Настройка семантических подписей для каждого типа запроса"""
        # Семантические подписи - наборы характерных слов для каждого типа
        self.semantic_signatures = {
            RequestType.INFORMATION_SEARCH: {
                'core_words': ['информация', 'новости', 'данные', 'факты', 'статистика', 'курс', 'цена', 'погода', 'время'],
                'question_words': ['что', 'как', 'когда', 'где', 'почему', 'сколько', 'какой', 'какая', 'какие'],
                'action_words': ['расскажи', 'объясни', 'покажи', 'найди', 'узнай', 'проверь', 'сравни'],
                'topic_indicators': ['последние', 'актуальные', 'свежие', 'новые', 'текущие', 'сегодня', 'сейчас']
            },
            RequestType.IMAGE: {
                'core_words': ['изображение', 'картинка', 'рисунок', 'фото', 'иллюстрация', 'визуализация'],
                'action_words': ['нарисуй', 'создай', 'сгенерируй', 'изобрази', 'покажи', 'визуализируй', 'сделай'],
                'style_words': ['стиль', 'художественный', 'реалистичный', 'мультяшный', 'аниме', 'фантастический'],
                'descriptive': ['красивый', 'яркий', 'детальный', 'цветной', 'черно-белый', 'большой', 'маленький'],
                'discussion_words': ['как', 'какой', 'варианты', 'идеи', 'концепция', 'подход']
            },
            RequestType.CREATIVE_WRITING: {
                'core_words': ['стих', 'стихотворение', 'рассказ', 'история', 'текст', 'пост', 'статья'],
                'action_words': ['напиши', 'сочини', 'придумай', 'создай', 'переведи', 'перефразируй'],
                'genre_words': ['сказка', 'фантастика', 'детектив', 'роман', 'новелла', 'эссе', 'очерк'],
                'style_words': ['поэтический', 'прозаический', 'литературный', 'художественный', 'официальный']
            },
            RequestType.TECHNICAL_HELP: {
                'core_words': ['код', 'программа', 'алгоритм', 'ошибка', 'баг', 'настройка', 'установка'],
                'action_words': ['помоги', 'исправь', 'настрой', 'объясни', 'покажи', 'проверь', 'отладь'],
                'tech_words': ['python', 'javascript', 'база', 'данных', 'сервер', 'api', 'функция', 'метод'],
                'problem_indicators': ['не_работает', 'ошибка', 'проблема', 'сломался', 'глючит', 'падает']
            },
            RequestType.ERROR_LEARNING: {
                'core_words': ['ошибка', 'неправильно', 'неверно', 'неточно', 'исправь', 'поправь'],
                'feedback_words': ['не то', 'не так', 'по-другому', 'иначе', 'лучше', 'хуже'],
                'memory_issues': ['забыл', 'потерял', 'не помнишь', 'не учел', 'упустил'],
                'repetition_issues': ['повторяешься', 'уже говорил', 'то же самое', 'одинаково'],
                'correction_words': ['исправь', 'поправь', 'измени', 'переделай', 'улучши'],
                'negative_indicators': ['плохо', 'неудачно', 'неподходяще', 'неуместно', 'некорректно']
            },
            RequestType.CONVERSATION: {
                'core_words': ['привет', 'дела', 'мнение', 'думаешь', 'считаешь', 'анекдот', 'шутка'],
                'greeting_words': ['привет', 'здравствуй', 'добро', 'утро', 'день', 'вечер', 'пока', 'досвидания'],
                'opinion_words': ['думаешь', 'считаешь', 'мнение', 'взгляд', 'позиция', 'отношение'],
                'casual_words': ['классно', 'круто', 'интересно', 'весело', 'скучно', 'нормально'],
                'memory_words': ['помнишь', 'вспомни', 'помни', 'как меня зовут', 'мое имя'],
                'personal_words': ['зови меня', 'меня зовут', 'называй', 'я']
            }
        }
    
    def analyze(self, message: str, chat_history: Optional[List[Dict]] = None) -> SemanticAnalysis:
        """
        Главный метод анализа запроса
        
        Args:
            message: Сообщение пользователя
            chat_history: История чата для контекста
            
        Returns:
            SemanticAnalysis: Полный анализ запроса
        """
        # Базовый анализ по паттернам
        request_type, confidence = self._classify_by_patterns(message)
        
        # Семантический анализ по подписям
        semantic_type, semantic_confidence = self._classify_by_semantic_signatures(message)
        
        # Комбинируем результаты паттернов и семантических подписей
        if semantic_confidence > confidence:
            request_type = semantic_type
            confidence = semantic_confidence
        elif semantic_confidence > 0.3:  # Если семантический анализ уверен
            # Средневзвешенная оценка
            confidence = (confidence + semantic_confidence) / 2
        
        # Извлекаем сущности и ключевые слова
        entities = self._extract_entities(message)
        keywords = self._extract_keywords(message)
        
        # Определяем намерение
        intent = self._determine_intent(message, request_type)
        
        # Анализируем контекстную релевантность
        context_relevance = self._analyze_context_relevance(message, chat_history)
        
        # Определяем приоритет
        priority = self._determine_priority(request_type, entities, keywords)
        
        # Создаем стратегию обработки
        strategy = self._create_processing_strategy(request_type, intent, entities)
        
        # Адаптируем системный промпт
        prompt_adaptation = self._adapt_system_prompt(request_type, intent, entities)
        
        # **Этап 3: Классификация Intent Mode (DISCUSSION vs EXECUTION)**
        intent_mode, intent_confidence = self._classify_intent_mode(message, chat_history)
        
        return SemanticAnalysis(
            request_type=request_type,
            priority=priority,
            confidence=confidence,
            entities=entities,
            keywords=keywords,
            intent=intent,
            context_relevance=context_relevance,
            suggested_strategy=strategy,
            system_prompt_adaptation=prompt_adaptation,
            intent_mode=intent_mode,
            intent_confidence=intent_confidence
        )
    
    def _classify_by_patterns(self, message: str) -> Tuple[RequestType, float]:
        """Классификация по регулярным выражениям"""
        message_lower = message.lower()
        max_matches = 0
        best_type = RequestType.CONVERSATION
        
        for request_type, patterns in self.patterns.items():
            matches = 0
            for pattern in patterns:
                if re.search(pattern, message_lower):
                    matches += 1
            
            if matches > max_matches:
                max_matches = matches
                best_type = request_type
        
        # Вычисляем уверенность
        total_patterns = sum(len(patterns) for patterns in self.patterns.values())
        confidence = min(0.9, max_matches / total_patterns * 5)  # Нормализуем
        
        return best_type, confidence
    
    def _classify_by_semantic_signatures(self, message: str) -> Tuple[RequestType, float]:
        """Классификация по семантическим подписям"""
        try:
            message_lower = message.lower()
            message_words = self._extract_meaningful_words(message_lower)
            message_word_set = set(message_words)
            
            max_score = 0
            best_type = RequestType.CONVERSATION
            
            for request_type, signature in self.semantic_signatures.items():
                score = 0
                total_weight = 0
                
                # Подсчитываем совпадения по каждой категории слов в подписи
                for category, words in signature.items():
                    category_weight = self._get_category_weight(category)
                    
                    # Улучшенный поиск совпадений для фраз и слов
                    matches = 0
                    for word in words:
                        if ' ' in word:  # Фразы
                            if word in message_lower:
                                matches += 3  # Фразы весят больше
                        else:  # Отдельные слова
                            if word in message_word_set:
                                matches += 1
                    
                    if matches > 0:
                        # Улучшенная нормализация
                        category_score = min(matches / max(len(words), 1), 2.0)
                        score += category_score * category_weight
                        total_weight += category_weight
                
                # Нормализуем счет только если есть совпадения
                if total_weight > 0:
                    normalized_score = score / total_weight
                    
                    # Бонус за множественные совпадения
                    if normalized_score > 0.4:
                        normalized_score = min(normalized_score * 1.15, 1.0)
                    
                    if normalized_score > max_score:
                        max_score = normalized_score
                        best_type = request_type
            
            # Ограничиваем уверенность
            confidence = min(0.95, max_score)
            
            return best_type, confidence
            
        except Exception as e:
            logging.debug(f"Ошибка семантической классификации: {e}")
            return RequestType.CONVERSATION, 0.1
    
    def _extract_meaningful_words(self, text: str) -> List[str]:
        """Извлечение значимых слов из текста"""
        # Удаляем знаки препинания и получаем слова
        words = re.findall(r'\b[а-яё]+\b', text, re.IGNORECASE)
        # Фильтруем стоп-слова и короткие слова
        meaningful_words = [word for word in words 
                          if len(word) > 2 and word.lower() not in self.stop_words]
        return meaningful_words
    
    def _get_category_weight(self, category: str) -> float:
        """Получение веса для категории слов"""
        weights = {
            'core_words': 3.0,        # Основные слова имеют максимальный вес
            'action_words': 2.8,      # Слова действия очень важны
            'question_words': 2.2,    # Вопросительные слова важны
            'tech_words': 2.5,        # Технические термины важны
            'topic_indicators': 2.0,  # Индикаторы темы
            'style_words': 1.8,       # Стилистические слова
            'problem_indicators': 2.5, # Индикаторы проблем
            'greeting_words': 2.3,    # Приветствия важны для диалогов
            'descriptive': 1.2,       # Описательные слова
            'genre_words': 2.0,       # Жанровые слова
            'opinion_words': 1.8,     # Слова мнения
            'casual_words': 1.2,      # Разговорные слова
            'memory_words': 3.0,      # Новая категория - слова памяти
            'personal_words': 2.8,    # Новая категория - персональные слова
            'discussion_words': 1.5   # Слова обсуждения
        }
        return weights.get(category, 1.0)
    
    def _extract_entities(self, message: str) -> List[str]:
        """Извлечение именованных сущностей"""
        entities = []
        
        # Простые паттерны для извлечения сущностей
        patterns = {
            'технологии': r'\b(GPT-?[0-9]+|Claude|Gemini|ChatGPT|ИИ|AI|Python|JavaScript|React)\b',
            'валюты': r'\b(доллар|рубль|евро|биткоин|USD|RUB|EUR|BTC)\b',
            'города': r'\b(Москва|Санкт-Петербург|Лондон|Нью-Йорк|Токио)\b',
            'компании': r'\b(Google|Apple|Microsoft|OpenAI|Яндекс|Сбер)\b'
        }
        
        for category, pattern in patterns.items():
            matches = re.findall(pattern, message, re.IGNORECASE)
            entities.extend([f"{category}:{match}" for match in matches])
        
        return entities[:10]  # Ограничиваем количество
    
    def _extract_keywords(self, message: str) -> List[str]:
        """Извлечение ключевых слов с учетом частотности и важности"""
        # Получаем значимые слова
        meaningful_words = self._extract_meaningful_words(message.lower())
        
        # Подсчитываем частотность
        word_counts = Counter(meaningful_words)
        
        # Сортируем по частотности и важности
        keywords = []
        for word, count in word_counts.most_common():
            # Добавляем важность на основе длины слова и частоты
            importance_score = count * (1 + len(word) / 10)
            keywords.append((word, importance_score))
        
        # Сортируем по важности и берем топ-15
        keywords.sort(key=lambda x: x[1], reverse=True)
        return [word for word, score in keywords[:15]]
    
    def _determine_intent(self, message: str, request_type: RequestType) -> str:
        """Определение конкретного намерения пользователя"""
        intents = {
            RequestType.INFORMATION_SEARCH: "получить актуальную информацию",
            RequestType.IMAGE: "создать визуальный контент",
            RequestType.CONVERSATION: "поддержать диалог",
            RequestType.CREATIVE_WRITING: "создать творческий текст",
            RequestType.TECHNICAL_HELP: "решить техническую задачу"
        }
        
        return intents.get(request_type, "общее взаимодействие")
    
    def _analyze_context_relevance(self, message: str, chat_history: Optional[List[Dict]]) -> float:
        """Анализ релевантности к предыдущему контексту с весами"""
        if not chat_history or len(chat_history) == 0:
            return 0.0
        
        # Получаем значимые слова текущего сообщения
        message_words = set(self._extract_meaningful_words(message.lower()))
        
        if len(message_words) == 0:
            return 0.0
        
        context_words = {}
        # Анализируем последние сообщения с весами по давности
        for i, msg in enumerate(reversed(chat_history[-5:])):  # Последние 5 сообщений
            if msg.get('content'):
                words = self._extract_meaningful_words(msg['content'].lower())
                # Вес уменьшается с давностью сообщения
                weight = 1.0 / (i + 1)
                for word in words:
                    context_words[word] = context_words.get(word, 0) + weight
        
        if not context_words:
            return 0.0
        
        # Вычисляем взвешенное пересечение
        relevance_score = 0.0
        for word in message_words:
            if word in context_words:
                relevance_score += context_words[word]
        
        # Нормализуем по количеству слов в текущем сообщении
        relevance = relevance_score / len(message_words)
        
        return min(1.0, relevance)  # Ограничиваем максимальным значением
    
    def _determine_priority(self, request_type: RequestType, entities: List[str], keywords: List[str]) -> Priority:
        """Определение приоритета обработки"""
        # Высокий приоритет для информационных запросов и генерации изображений
        if request_type in [RequestType.INFORMATION_SEARCH, RequestType.IMAGE]:
            return Priority.HIGH
        
        # Средний приоритет для технической помощи
        if request_type == RequestType.TECHNICAL_HELP:
            return Priority.MEDIUM
        
        # Проверяем срочные ключевые слова
        urgent_keywords = ['срочно', 'быстро', 'немедленно', 'ошибка', 'проблема', 'не работает']
        if any(keyword in ' '.join(keywords) for keyword in urgent_keywords):
            return Priority.HIGH
        
        return Priority.LOW
    
    def _create_processing_strategy(self, request_type: RequestType, intent: str, entities: List[str]) -> str:
        """Создание стратегии обработки запроса"""
        strategies = {
            RequestType.INFORMATION_SEARCH: "Активировать поиск информации → Анализ результатов → Структурированный ответ",
            RequestType.IMAGE: "Анализ описания → Оптимизация промпта → Генерация изображения → Описание результата",
            RequestType.CONVERSATION: "Контекстуальный диалог → Поддержание беседы",
            RequestType.CREATIVE_WRITING: "Анализ творческого задания → Генерация контента → Стилистическая обработка",
            RequestType.TECHNICAL_HELP: "Анализ технической проблемы → Поиск решения → Пошаговые инструкции"
        }
        
        base_strategy = strategies.get(request_type, "Стандартная обработка")
        
        # Добавляем специфику на основе сущностей
        if entities:
            entity_info = f" [Учесть: {', '.join(entities[:3])}]"
            base_strategy += entity_info
        
        return base_strategy
    
    def _adapt_system_prompt(self, request_type: RequestType, intent: str, entities: List[str]) -> str:
        """Адаптация системного промпта под тип запроса"""
        adaptations = {
            RequestType.INFORMATION_SEARCH: """РЕЖИМ: ИНФОРМАЦИОННЫЙ ПОИСК
Приоритет: Актуальность и точность данных
Действия: Обязательно использовать локальный поиск, структурировать ответ, указывать источники
Стиль: Информативный, фактический""",

            RequestType.IMAGE: """РЕЖИМ: РАБОТА С ИЗОБРАЖЕНИЯМИ  
Приоритет: Детальность описания и художественная ценность
Действия: Проанализировать описание, обогатить промпт, создать изображение или обсудить варианты
Стиль: Творческий, визуально-ориентированный""",

            RequestType.CONVERSATION: """РЕЖИМ: ДИАЛОГ
Приоритет: Естественность общения и поддержание контекста
Действия: Поддерживать беседу, учитывать историю, быть дружелюбным
Стиль: Разговорный, эмпатичный""",

            RequestType.CREATIVE_WRITING: """РЕЖИМ: ТВОРЧЕСКОЕ ПИСЬМО
Приоритет: Креативность и литературное качество
Действия: Создать оригинальный контент, учесть жанр и стиль
Стиль: Художественный, выразительный""",

            RequestType.TECHNICAL_HELP: """РЕЖИМ: ТЕХНИЧЕСКАЯ ПОМОЩЬ
Приоритет: Точность решения и понятность объяснения
Действия: Проанализировать проблему, предложить решение, дать инструкции
Стиль: Технический, структурированный"""
        }
        
        base_adaptation = adaptations.get(request_type, "РЕЖИМ: СТАНДАРТНЫЙ")
        
        # Добавляем контекст сущностей
        if entities:
            entity_context = f"\nКОНТЕКСТ: Обратить внимание на {', '.join(entities[:3])}"
            base_adaptation += entity_context
        
        return base_adaptation
    
    def get_analysis_summary(self, analysis: SemanticAnalysis) -> str:
        """Создание краткого описания анализа для логирования"""
        return (f"Тип: {analysis.request_type.value}, "
                f"Уверенность: {analysis.confidence:.2f}, "
                f"Приоритет: {analysis.priority.value}, "
                f"Намерение: {analysis.intent}, "
                f"Режим: {analysis.intent_mode.value}")
    
    # **Этап 3: Методы классификации Intent Mode**
    def _calculate_discussion_score(self, message: str) -> float:
        """Вычисляет оценку для режима DISCUSSION"""
        message_lower = message.lower()
        score = 0.0
        
        # **КРИТИЧЕСКАЯ ЛОГИКА: Запросы нескольких вариантов = DISCUSSION**
        import re
        for phrase in self.discussion_patterns['multiple_options']:
            if phrase.startswith(r'\d+'):  # Регулярное выражение
                if re.search(phrase, message_lower):
                    score += 5.0  # Очень высокий вес для числовых запросов вариантов
            elif phrase in message_lower:
                score += 5.0  # Очень высокий вес для множественных вариантов
        
        # Вопросительные конструкции (вес 3.0)
        for word in self.discussion_patterns['question_starters']:
            if word in message_lower:
                score += 3.0
        
        # Консультативные слова (вес 2.8)
        for phrase in self.discussion_patterns['consultation_words']:
            if phrase in message_lower:
                score += 2.8
        
        # Индикаторы планирования (вес 2.5)
        for phrase in self.discussion_patterns['planning_indicators']:
            if phrase in message_lower:
                score += 2.5
        
        # Слова сравнения (вес 2.0)
        for word in self.discussion_patterns['comparison_words']:
            if word in message_lower:
                score += 2.0
        
        # Маркеры неуверенности (вес 1.5)
        for phrase in self.discussion_patterns['uncertainty_markers']:
            if phrase in message_lower:
                score += 1.5
        
        return score

    def _calculate_execution_score(self, message: str) -> float:
        """Вычисляет оценку для режима EXECUTION"""
        message_lower = message.lower()
        score = 0.0
        
        # **КРИТИЧЕСКАЯ ЛОГИКА: Проверяем наличие запроса множественных вариантов**
        import re
        has_multiple_options_request = False
        for phrase in self.discussion_patterns['multiple_options']:
            if phrase.startswith(r'\d+'):  # Регулярное выражение
                if re.search(phrase, message_lower):
                    has_multiple_options_request = True
                    break
            elif phrase in message_lower:
                has_multiple_options_request = True
                break
        
        # Императивные команды (вес зависит от контекста)
        for word in self.execution_patterns['imperative_commands']:
            if word in message_lower:
                if has_multiple_options_request:
                    score += 1.0  # Сильно ослабляем вес если есть запрос вариантов
                else:
                    score += 3.0  # Обычный вес
        
        # Прямые запросы (вес 2.5)
        for phrase in self.execution_patterns['direct_requests']:
            if phrase in message_lower:
                score += 2.5
        
        # Маркеры немедленности (вес 2.0)
        for phrase in self.execution_patterns['immediate_actions']:
            if phrase in message_lower:
                score += 2.0
        
        # Маркеры уверенности (вес 1.8)
        for word in self.execution_patterns['certainty_markers']:
            if word in message_lower:
                score += 1.8
        
        # Запросы единственного результата (вес 2.5)
        for phrase in self.execution_patterns['single_result']:
            if phrase in message_lower:
                score += 2.5
        
        return score

    def _classify_intent_mode(self, message: str, chat_history: Optional[List[Dict]] = None) -> Tuple[IntentMode, float]:
        """Главный метод классификации Intent Mode"""
        discussion_score = self._calculate_discussion_score(message)
        execution_score = self._calculate_execution_score(message)
        
        # Контекстный анализ предыдущих сообщений
        context_bonus = self._analyze_intent_context(chat_history) if chat_history else 0.0
        
        # Применяем контекстный бонус
        if context_bonus > 0:
            execution_score += context_bonus  # Если ранее обсуждали, больше шансов на исполнение
        
        # Определяем режим
        if discussion_score > execution_score + 0.5:
            confidence = min(0.95, discussion_score / (discussion_score + execution_score + 1))
            return IntentMode.DISCUSSION, confidence
        elif execution_score > discussion_score + 0.5:
            confidence = min(0.95, execution_score / (discussion_score + execution_score + 1))
            return IntentMode.EXECUTION, confidence
        else:
            # HYBRID режим - требует уточнения
            total_score = discussion_score + execution_score
            confidence = 0.3 + (total_score / 20)  # Низкая уверенность для гибридного режима
            return IntentMode.HYBRID, min(0.7, confidence)

    def _analyze_intent_context(self, chat_history: List[Dict]) -> float:
        """Анализирует предыдущие сообщения для контекстного определения intent mode"""
        if not chat_history or len(chat_history) < 2:
            return 0.0
        
        # Проверяем последние 3 сообщения на наличие discussion паттернов
        recent_messages = chat_history[-3:]
        discussion_count = 0
        
        for msg in recent_messages:
            if isinstance(msg, dict) and 'content' in msg:
                content = msg['content'].lower()
                # Если есть вопросы или обсуждение - увеличиваем шанс на execution в следующем сообщении
                for pattern_group in self.discussion_patterns.values():
                    for pattern in pattern_group:
                        if pattern in content:
                            discussion_count += 1
                            break
        
        # Если было обсуждение, повышаем шанс исполнения
        return discussion_count * 1.0  # Бонус к execution score
    
    def detect_continuation(self, message: str, chat_history: Optional[List[Dict]] = None) -> bool:
        """
        Определяет, продолжает ли пользователь предыдущую тему
        
        Args:
            message: Текущее сообщение пользователя
            chat_history: История чата для анализа контекста
            
        Returns:
            bool: True если это продолжение темы, False если новая тема
        """
        message_lower = message.lower().strip()
        
        # 1. Проверяем прямые фразы продолжения
        for phrase in self.continuation_phrases:
            if phrase in message_lower:
                logging.info(f"🧠 Детектор продолжения: найдена фраза '{phrase}'")
                return True
        
        # 2. Проверяем индикаторы новой темы
        for indicator in self.new_topic_indicators:
            if indicator in message_lower:
                logging.info(f"🧠 Детектор продолжения: найден индикатор новой темы '{indicator}'")
                return False
        
        # 3. Анализ коротких сообщений (часто являются продолжением)
        words = message.split()
        if len(words) <= 3:
            # Короткие вопросы типа "как?", "что?", "да?", "дальше?"
            if any(w in message_lower for w in ['как', 'что', 'где', 'когда', 'да', 'дальше', 'ещё']):
                logging.info(f"🧠 Детектор продолжения: короткий уточняющий вопрос")
                return True
        
        # 4. Проверяем отсутствие конкретных существительных (признак продолжения)
        if len(words) <= 5:
            # Извлекаем значимые слова
            meaningful_words = self._extract_meaningful_words(message_lower)
            
            # Если нет конкретных объектов/тем - вероятно продолжение
            concrete_nouns = 0
            for word in meaningful_words:
                # Простая эвристика: слова длиннее 4 символов часто конкретные
                if len(word) > 4 and word not in self.stop_words:
                    concrete_nouns += 1
            
            if concrete_nouns == 0 and len(meaningful_words) <= 2:
                logging.info(f"🧠 Детектор продолжения: отсутствие конкретной тематики")
                return True
        
        # 5. Анализ контекста последнего сообщения
        if chat_history and len(chat_history) > 0:
            last_message = chat_history[-1]
            if isinstance(last_message, dict) and 'content' in last_message:
                last_content = last_message['content'].lower()
                current_words = set(self._extract_meaningful_words(message_lower))
                last_words = set(self._extract_meaningful_words(last_content))
                
                # Если есть общие ключевые слова - вероятно продолжение
                common_words = current_words.intersection(last_words)
                if len(common_words) > 0:
                    overlap_ratio = len(common_words) / max(len(current_words), 1)
                    if overlap_ratio > 0.3:  # 30% пересечения
                        logging.info(f"🧠 Детектор продолжения: пересечение с предыдущим сообщением ({overlap_ratio:.2f})")
                        return True
        
        # 6. Сохраняем контекст текущей темы для следующего анализа
        self.last_topic_context = {
            'keywords': self._extract_meaningful_words(message_lower),
            'timestamp': 'current',
            'message_length': len(words)
        }
        
        logging.info(f"🧠 Детектор продолжения: определена новая тема")
        return False