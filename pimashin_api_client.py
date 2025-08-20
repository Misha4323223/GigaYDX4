"""
Local Search Service - Локальная поисковая система на базе Яндекс.Поиск API
Реплика архитектуры PimashinAPI с интеграцией Яндекс Cloud API

Основные возможности:
- Поиск через официальный Яндекс.Поиск Cloud API
- Специализация на русскоязычном контенте
- Высококачественные результаты поиска
- Точно такой же интерфейс как PimashinAPI
"""

import logging
import json
import time
import random
import re
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from datetime import datetime
from yandex_search_provider import YandexSearchProvider


@dataclass
class PimashinSearchResult:
    """Результат поиска PimashinAPI"""
    title: str
    url: str
    snippet: str
    source: str = ""
    published_date: Optional[str] = None
    relevance_score: float = 0.0
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'title': self.title,
            'url': self.url,
            'snippet': self.snippet,
            'source': self.source,
            'published_date': self.published_date,
            'relevance_score': self.relevance_score
        }


class PimashinAPIClient:
    """Локальная реализация PimashinAPI - сохраняет тот же интерфейс"""
    
    def __init__(self):
        """Инициализация локального клиента с Яндекс.Поиск API"""
        
        # Инициализируем Яндекс провайдер
        self.yandex_provider = YandexSearchProvider()
        
        # Поддерживаемые категории (тот же интерфейс)
        self.supported_categories = [
            'web',      # Общий веб-поиск
            'news',     # Новости
            'tech',     # Технические ресурсы
            'wiki',     # Wikipedia и справочники
            'social'    # Социальные сети и форумы
        ]
        
        # Статистика использования
        self.stats = {
            'total_requests': 0,
            'successful_requests': 0,
            'failed_requests': 0,
            'total_results': 0
        }
        
        # Русскоязычные паттерны
        self.russian_patterns = [
            re.compile(r'[а-яё]', re.IGNORECASE),
            re.compile(r'[А-ЯЁ]')
        ]
        
        logging.info("PimashinAPI клиент инициализирован")
    
    def search(self, query: str, category: str = 'web', max_results: int = 10) -> List[PimashinSearchResult]:
        """
        Основной метод поиска (такой же интерфейс как в PimashinAPI)
        
        Args:
            query: Поисковый запрос
            category: Категория поиска (web, news, tech, wiki, social)
            max_results: Максимальное количество результатов
            
        Returns:
            Список результатов поиска
        """
        
        if not query.strip():
            return []
        
        # Обновляем статистику
        self.stats['total_requests'] += 1
        
        try:
            # Определяем тип поиска на основе категории
            if category == 'news':
                raw_results = self.yandex_provider._search_news_sites(query, max_results)
            elif category == 'tech':
                raw_results = self.yandex_provider._search_programming_sites(query, max_results)
            elif category == 'wiki':
                raw_results = self.yandex_provider.search_wikipedia(query, max_results)
            else:  # 'web' или любая другая категория
                raw_results = self.yandex_provider.search_russian_content(query, max_results)
            
            # Преобразуем в PimashinSearchResult
            results = []
            for result in raw_results:
                search_result = PimashinSearchResult(
                    title=result.get('title', ''),
                    url=result.get('url', ''),
                    snippet=result.get('snippet', ''),
                    source=result.get('source', ''),
                    published_date=None,
                    relevance_score=self._calculate_relevance(query, result)
                )
                results.append(search_result)
            
            # Обновляем статистику
            self.stats['successful_requests'] += 1
            self.stats['total_results'] += len(results)
            
            logging.info(f"Яндекс.Поиск: найдено {len(results)} результатов для '{query}' (категория: {category})")
            
            return results
            
        except Exception as e:
            logging.error(f"Ошибка Яндекс.Поиск: {e}")
            self.stats['failed_requests'] += 1
            return []
    
    def _calculate_relevance(self, query: str, result: Dict[str, Any]) -> float:
        """Расчет релевантности для поиска"""
        
        score = 0.0
        query_words = set(query.lower().split())
        
        title = result.get('title', '').lower()
        snippet = result.get('snippet', '').lower()
        
        # Проверяем совпадения в заголовке (больший вес)
        title_matches = sum(1 for word in query_words if word in title)
        score += title_matches * 0.4
        
        # Проверяем совпадения в описании
        snippet_matches = sum(1 for word in query_words if word in snippet)
        score += snippet_matches * 0.2
        
        # Бонус для русскоязычных результатов
        if self._contains_russian_text(f"{title} {snippet}"):
            score += 0.3
        
        # Бонус для известных русских сайтов
        url = result.get('url', '').lower()
        if any(domain in url for domain in ['.ru', '.рф', 'lenta.ru', 'ria.ru', 'habr.com']):
            score += 0.2
        
        return min(score, 1.0)  # Нормализуем к [0, 1]
    
    def _contains_russian_text(self, text: str) -> bool:
        """Проверка наличия русского текста"""
        for pattern in self.russian_patterns:
            if pattern.search(text):
                return True
        return False
    
    def format_results_for_display(self, results: List[PimashinSearchResult], search_type: str = "поиск") -> str:
        """
        Форматирование результатов для отображения
        
        Args:
            results: Список результатов поиска
            search_type: Тип поиска для отображения
            
        Returns:
            Отформатированная строка с результатами
        """
        
        if not results:
            return f"Яндекс.Поиск: результаты не найдены."
        
        formatted = f"🔍 **Яндекс.Поиск ({search_type})** — найдено {len(results)} результатов:\n\n"
        
        for i, result in enumerate(results, 1):
            title = result.title if result.title else "Без названия"
            snippet = result.snippet[:200] + "..." if len(result.snippet) > 200 else result.snippet
            source = result.source if result.source else "Неизвестный источник"
            
            formatted += f"**{i}. {title}**\n"
            formatted += f"🔗 {result.url}\n"
            formatted += f"📝 {snippet}\n"
            formatted += f"📰 *Источник: {source}*\n\n"
        
        return formatted
    
    def get_stats(self) -> Dict[str, Any]:
        """Получение статистики работы клиента"""
        yandex_stats = self.yandex_provider.get_stats()
        
        return {
            'pimashin_api_enabled': True,
            'provider': 'Яндекс.Поиск API',
            'supported_categories': self.supported_categories,
            'statistics': self.stats,
            'yandex_provider': yandex_stats,
            'features': [
                'Русскоязычная специализация',
                'Категоризированный поиск',
                'Высокая релевантность результатов',
                'Поддержка новостей и IT-контента',
                'Интеграция с Википедией'
            ]
        }
    
    def is_available(self) -> bool:
        """Проверка доступности сервиса"""
        return self.yandex_provider.enabled
    
    def get_supported_categories(self) -> List[str]:
        """Получение списка поддерживаемых категорий"""
        return self.supported_categories.copy()