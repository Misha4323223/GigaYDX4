import logging
from typing import Optional, Dict, Any
from pimashin_api_client import PimashinAPIClient

class SearchService:
    """Поисковый сервис на базе Яндекс.Поиск API с русскоязычной специализацией"""
    
    def __init__(self):
        self.enabled = True
        
        # Инициализируем локальный поисковый клиент
        try:
            self.pimashin_client = PimashinAPIClient()
            logging.info("Яндекс.Поиск сервис инициализирован")
        except Exception as e:
            self.pimashin_client = None
            logging.error(f"Не удалось инициализировать Яндекс.Поиск: {e}")
        
        logging.info("SearchService инициализирован с Яндекс.Поиск API")
    
    def search(self, query: str, semantic_analysis=None, user_context: Optional[Dict[str, Any]] = None) -> Optional[Dict[str, Any]]:
        """Поиск информации в интернете через Яндекс.Поиск API
        
        Returns:
            Словарь с результатами поиска в формате:
            {
                'query': str,
                'results': List[PimashinSearchResult],
                'total_results': int,
                'category': str
            }
        """
        
        if not self.enabled or not self.pimashin_client:
            return None
        
        try:
            # Определяем категорию поиска на основе семантического анализа
            category = self._determine_category(semantic_analysis)
            
            # Выполняем поиск
            results = self.pimashin_client.search(query, category=category, max_results=10)
            
            if not results:
                return {
                    'query': query,
                    'results': [],
                    'total_results': 0,
                    'category': category,
                    'error': f"Яндекс.Поиск: не удалось найти актуальную информацию по запросу '{query}'."
                }
            
            # Возвращаем структурированные данные
            return {
                'query': query,
                'results': results,
                'total_results': len(results),
                'category': category
            }
            
        except Exception as e:
            logging.error(f"Ошибка Яндекс.Поиск: {e}")
            return {
                'query': query,
                'results': [],
                'total_results': 0,
                'category': 'web',
                'error': f"Ошибка поиска: временные проблемы с поиском по запросу '{query}'. Попробуйте позже."
            }
    
    def _determine_category(self, semantic_analysis) -> str:
        """Определение категории поиска на основе семантического анализа"""
        
        if not semantic_analysis:
            return 'web'
        
        # Получаем тип запроса
        request_type = getattr(semantic_analysis, 'request_type', None)
        keywords = getattr(semantic_analysis, 'keywords', [])
        
        # Определяем категорию
        if request_type and hasattr(request_type, 'value'):
            if request_type.value == 'information_search':
                # Проверяем ключевые слова для уточнения
                keywords_str = ' '.join(keywords).lower()
                
                if any(word in keywords_str for word in ['новости', 'события', 'случилось', 'произошло']):
                    return 'news'
                elif any(word in keywords_str for word in ['технология', 'программирование', 'разработка', 'код']):
                    return 'tech'
                elif any(word in keywords_str for word in ['википедия', 'определение', 'что такое']):
                    return 'wiki'
                else:
                    return 'web'
        
        return 'web'
    
    def get_stats(self) -> Dict[str, Any]:
        """Получение статистики работы поискового сервиса"""
        
        stats = {
            'service_enabled': self.enabled,
            'pimashin_api_enabled': self.pimashin_client is not None
        }
        
        # Добавляем статистику PimashinAPI
        if self.pimashin_client:
            stats.update(self.pimashin_client.get_stats())
            
        return stats