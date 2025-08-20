"""
Fallback Search Provider - Резервный поисковый провайдер
Использует встроенные функции и локальную базу знаний для поиска
"""

import logging
import time
from typing import List, Dict, Any, Optional
from datetime import datetime

class FallbackSearchProvider:
    """Резервный поисковый провайдер для русскоязычного контента"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.enabled = True
        
        # База знаний для популярных запросов
        self.knowledge_base = {
            'python': {
                'title': 'Python - объектно-ориентированный язык программирования',
                'url': 'https://python.org',
                'snippet': 'Python — высокоуровневый язык программирования общего назначения с динамической строгой типизацией и автоматическим управлением памятью.',
                'source': 'База знаний'
            },
            'программирование': {
                'title': 'Программирование - процесс создания компьютерных программ',
                'url': 'https://ru.wikipedia.org/wiki/Программирование',
                'snippet': 'Программирование — процесс создания компьютерных программ. Процесс программирования обычно содержит анализ задачи, проектирование программы, кодирование и тестирование.',
                'source': 'База знаний'
            },
            'искусственный интеллект': {
                'title': 'Искусственный интеллект - технология имитации человеческого мышления',
                'url': 'https://ru.wikipedia.org/wiki/Искусственный_интеллект',
                'snippet': 'Искусственный интеллект — технология создания интеллектуальных машин и компьютерных программ, способных выполнять задачи, обычно требующие человеческого интеллекта.',
                'source': 'База знаний'
            },
            'машинное обучение': {
                'title': 'Машинное обучение - метод анализа данных',
                'url': 'https://ru.wikipedia.org/wiki/Машинное_обучение',
                'snippet': 'Машинное обучение — класс методов искусственного интеллекта, характерной чертой которых является не прямое решение задачи, а обучение в процессе применения решений множества сходных задач.',
                'source': 'База знаний'
            },
            'нейронные сети': {
                'title': 'Нейронные сети - модель обработки информации',
                'url': 'https://ru.wikipedia.org/wiki/Искусственная_нейронная_сеть',
                'snippet': 'Искусственная нейронная сеть — математическая модель, а также её программное или аппаратное воплощение, построенная по принципу организации и функционирования биологических нейронных сетей.',
                'source': 'База знаний'
            },
            'веб разработка': {
                'title': 'Веб-разработка - создание веб-сайтов и веб-приложений',
                'url': 'https://ru.wikipedia.org/wiki/Веб-разработка',
                'snippet': 'Веб-разработка — процесс создания веб-сайта или веб-приложения. Основными этапами процесса являются веб-дизайн, вёрстка веб-страниц, программирование на стороне клиента и сервера.',
                'source': 'База знаний'
            },
            'javascript': {
                'title': 'JavaScript - язык программирования для веб',
                'url': 'https://javascript.info',
                'snippet': 'JavaScript — мультипарадигмальный язык программирования. Поддерживает объектно-ориентированный, императивный и функциональный стили. Является реализацией стандарта ECMAScript.',
                'source': 'База знаний'
            },
            'react': {
                'title': 'React - библиотека для создания пользовательских интерфейсов',
                'url': 'https://react.dev',
                'snippet': 'React — открытая библиотека JavaScript для создания пользовательских интерфейсов. React позволяет создавать интерактивные UI с помощью декларативного подхода.',
                'source': 'База знаний'
            },
            'flask': {
                'title': 'Flask - микрофреймворк для веб-разработки на Python',
                'url': 'https://flask.palletsprojects.com',
                'snippet': 'Flask — микрофреймворк для создания веб-приложений на языке программирования Python, использующий набор инструментов Werkzeug, а также шаблонизатор Jinja2.',
                'source': 'База знаний'
            },
            'api': {
                'title': 'API - интерфейс программирования приложений',
                'url': 'https://ru.wikipedia.org/wiki/API',
                'snippet': 'API (Application Programming Interface) — описание способов взаимодействия одной компьютерной программы с другими. Обычно входит в состав SDK.',
                'source': 'База знаний'
            }
        }
        
        # Русскоязычные IT-сайты для рекомендаций
        self.russian_sites = {
            'habr.com': 'Хабр - крупнейший IT-портал России',
            'vc.ru': 'VC.RU - платформа о бизнесе и технологиях',
            'tproger.ru': 'Tproger - сайт для программистов',
            'proglib.io': 'Proglib - библиотека программиста',
            'ru.wikipedia.org': 'Русская Википедия'
        }
        
        self.logger.info("Резервный поисковый провайдер инициализирован")
    
    def search_russian_content(self, query: str, max_results: int = 10) -> List[Dict[str, Any]]:
        """Поиск в локальной базе знаний"""
        results = []
        query_lower = query.lower()
        
        try:
            # Ищем точные совпадения
            for key, data in self.knowledge_base.items():
                if key in query_lower:
                    results.append({
                        'title': data['title'],
                        'url': data['url'],
                        'snippet': data['snippet'],
                        'source': f'Локальная база знаний',
                        'published_date': None,
                        'relevance_score': 1.0
                    })
                    
            # Если точных совпадений нет, ищем по ключевым словам
            if not results:
                keywords = ['программирование', 'python', 'javascript', 'веб', 'api', 'машинное', 'нейронные', 'искусственный']
                for keyword in keywords:
                    if keyword in query_lower and keyword in self.knowledge_base:
                        data = self.knowledge_base[keyword]
                        results.append({
                            'title': data['title'],
                            'url': data['url'],
                            'snippet': data['snippet'],
                            'source': f'Локальная база знаний (по ключевому слову)',
                            'published_date': None,
                            'relevance_score': 0.8
                        })
                        
            # Добавляем общие рекомендации для поиска
            if not results:
                results.append({
                    'title': f'Поиск информации по запросу: {query}',
                    'url': f'https://yandex.ru/search/?text={query.replace(" ", "+")}',
                    'snippet': f'Рекомендуем использовать Яндекс для поиска актуальной информации по запросу "{query}". Также можете обратиться к специализированным ресурсам.',
                    'source': 'Рекомендации поиска',
                    'published_date': None,
                    'relevance_score': 0.5
                })
                
                # Добавляем ссылки на популярные русскоязычные сайты
                for domain, description in list(self.russian_sites.items())[:3]:
                    results.append({
                        'title': description,
                        'url': f'https://{domain}/search?q={query.replace(" ", "+")}',
                        'snippet': f'Поиск по запросу "{query}" на {description}. Этот ресурс содержит актуальную информацию на русском языке.',
                        'source': 'Рекомендуемые ресурсы',
                        'published_date': None,
                        'relevance_score': 0.6
                    })
            
            self.logger.info(f"Резервный поиск: найдено {len(results)} результатов для '{query}'")
            return results[:max_results]
            
        except Exception as e:
            self.logger.error(f"Ошибка резервного поиска: {e}")
            return []
    
    def _search_programming_sites(self, query: str, max_results: int) -> List[Dict[str, Any]]:
        """Поиск по программистским ресурсам"""
        results = []
        
        programming_sites = [
            ('habr.com', 'Хабр'),
            ('tproger.ru', 'Tproger'),
            ('proglib.io', 'Proglib')
        ]
        
        for domain, name in programming_sites[:max_results]:
            results.append({
                'title': f'{query} - поиск на {name}',
                'url': f'https://{domain}/search?q={query.replace(" ", "+")}',
                'snippet': f'Результаты поиска по запросу "{query}" на {name} - ведущем русскоязычном ресурсе для разработчиков.',
                'source': f'Рекомендации ({name})',
                'published_date': None,
                'relevance_score': 0.7
            })
        
        return results
    
    def _search_news_sites(self, query: str, max_results: int) -> List[Dict[str, Any]]:
        """Поиск по новостным ресурсам"""
        results = []
        
        news_sites = [
            ('lenta.ru', 'Лента.ру'),
            ('ria.ru', 'РИА Новости'),
            ('rt.com', 'RT на русском')
        ]
        
        for domain, name in news_sites[:max_results]:
            results.append({
                'title': f'Новости: {query}',
                'url': f'https://{domain}/search?q={query.replace(" ", "+")}',
                'snippet': f'Актуальные новости и материалы по теме "{query}" от {name}.',
                'source': f'Новостные ресурсы ({name})',
                'published_date': None,
                'relevance_score': 0.7
            })
        
        return results
    
    def search_wikipedia(self, query: str, max_results: int = 5) -> List[Dict[str, Any]]:
        """Поиск в Википедии"""
        results = []
        
        # Проверяем наличие информации в локальной базе
        query_lower = query.lower()
        for key, data in self.knowledge_base.items():
            if key in query_lower and 'wikipedia' in data['url']:
                results.append({
                    'title': data['title'],
                    'url': data['url'],
                    'snippet': data['snippet'],
                    'source': 'Локальная база знаний (Википедия)',
                    'published_date': None,
                    'relevance_score': 1.0
                })
        
        # Добавляем общую ссылку на Википедию
        if len(results) < max_results:
            results.append({
                'title': f'{query} - Википедия',
                'url': f'https://ru.wikipedia.org/wiki/{query.replace(" ", "_")}',
                'snippet': f'Статья о "{query}" в русской Википедии. Энциклопедические сведения на русском языке.',
                'source': 'Русская Википедия',
                'published_date': None,
                'relevance_score': 0.8
            })
        
        return results[:max_results]
    
    def get_stats(self) -> Dict[str, Any]:
        """Получение статистики работы резервного поисковика"""
        return {
            'provider': 'Резервный поисковый провайдер',
            'enabled': self.enabled,
            'api_configured': True,
            'knowledge_base_size': len(self.knowledge_base),
            'supported_features': [
                'Локальная база знаний',
                'Рекомендации ресурсов',
                'IT-тематика',
                'Русскоязычный контент'
            ]
        }