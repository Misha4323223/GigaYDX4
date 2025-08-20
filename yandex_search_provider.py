"""
Yandex Search Provider - Поисковый провайдер на базе Яндекс.Поиск API
Замена DuckDuckGo на официальный Яндекс.Поиск Cloud API

Основные возможности:
- Поиск через официальный Яндекс.Поиск API
- Специализация на русскоязычном контенте
- Высококачественные результаты поиска
- Совместимость с интерфейсом PimashinAPI
"""

import logging
import json
import os
import time
import xml.etree.ElementTree as ET
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from datetime import datetime
import requests
from urllib.parse import urlencode
import re
from concurrent.futures import ThreadPoolExecutor, as_completed

@dataclass
class YandexSearchResult:
    """Результат поиска Яндекс API"""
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


class YandexSearchProvider:
    """Поисковый провайдер на базе Яндекс.Поиск API"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
        # Получаем ключи из переменных окружения
        self.api_key = os.environ.get("YANDEX_API_KEY")  # Yandex Cloud API Key
        self.folder_id = os.environ.get("YANDEX_FOLDER_ID")  # Yandex Cloud Folder ID
        
        # Официальный эндпоинт Yandex Cloud Search API
        self.base_url = "https://yandex.com/search/xml"
        
        # Проверяем наличие всех необходимых ключей
        if not all([self.api_key, self.folder_id]):
            self.logger.error("Отсутствуют ключи Яндекс API. Проверьте переменные окружения: YANDEX_API_KEY, YANDEX_FOLDER_ID")
            self.enabled = False
        else:
            self.enabled = True
            self.logger.info("Яндекс.Поиск API инициализирован успешно")
        
        # Категории русскоязычных сайтов для специализированного поиска
        self.russian_news_sites = [
            'lenta.ru', 'ria.ru', 'rt.com', 'tass.ru', 'interfax.ru', 
            'rbc.ru', 'kommersant.ru', 'vedomosti.ru', 'gazeta.ru'
        ]
        
        self.russian_tech_sites = [
            'habr.com', 'vc.ru', 'tproger.ru', 'pythonworld.ru', 
            'proglib.io', 'dev.to', 'medium.com'
        ]
        
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        }
        
        # Настройки для извлечения контента
        self.content_extraction = True  # Включить извлечение полного контента
        self.max_content_length = 800   # Максимум символов из каждой статьи
        self.content_timeout = 8        # Таймаут для загрузки страниц
        self.extract_for_top_results = 3 # Сколько топ результатов обрабатывать
    
    def search_russian_content(self, query: str, max_results: int = 10) -> List[Dict[str, Any]]:
        """Поиск актуального русскоязычного контента через Яндекс API"""
        if not self.enabled:
            self.logger.error("Яндекс.Поиск API не доступен")
            return []
        
        all_results = []
        
        try:
            # Основной поиск через Яндекс API
            main_results = self._search_yandex_api(query, max_results)
            all_results.extend(main_results)
            
            # Для программирования - специализированный поиск по IT-сайтам
            if any(word in query.lower() for word in ['программирование', 'python', 'код', 'разработка', 'it', 'технологии']):
                tech_results = self._search_programming_sites(query, min(3, max_results))
                all_results.extend(tech_results)
            
            # Для новостей - поиск по новостным сайтам
            elif any(word in query.lower() for word in ['новости', 'события', 'случилось', 'произошло']):
                news_results = self._search_news_sites(query, min(5, max_results))
                all_results.extend(news_results)
            
            # Удаляем дубликаты по URL
            seen_urls = set()
            unique_results = []
            for result in all_results:
                if result.get('url') not in seen_urls:
                    seen_urls.add(result.get('url'))
                    unique_results.append(result)
            
            return unique_results[:max_results]
            
        except Exception as e:
            self.logger.error(f"Ошибка поиска через Яндекс API: {e}")
            return []
    
    def _search_yandex_api(self, query: str, max_results: int) -> List[Dict[str, Any]]:
        """Основной поиск через Яндекс.Поиск API"""
        results = []
        
        try:
            # Параметры запроса к Yandex Cloud Search API
            params = {
                'folderid': self.folder_id,
                'apikey': self.api_key,
                'query': query,
                'lr': '225',  # Россия
                'l10n': 'ru',  # Русский язык
                'sortby': 'rlv',  # Сортировка по релевантности
                'filter': 'moderate',  # Умеренная фильтрация
                'maxpassages': '3',  # Количество отрывков
                'groupby': f'attr=d.mode=deep.groups-on-page={min(max_results, 10)}.docs-in-group=1'
            }
            
            # Выполняем запрос
            response = requests.get(self.base_url, params=params, headers=self.headers, timeout=10)
            response.raise_for_status()
            
            # Парсим XML ответ
            results = self._parse_yandex_xml(response.text)
            
            if results:
                self.logger.info(f"Яндекс API: найдено {len(results)} результатов для '{query}'")
            else:
                self.logger.warning(f"Яндекс API: результаты не найдены для '{query}'")
                
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Ошибка запроса к Яндекс API: {e}")
        except Exception as e:
            self.logger.error(f"Ошибка обработки ответа Яндекс API: {e}")
        
        return results
    
    def _parse_yandex_xml(self, xml_content: str) -> List[Dict[str, Any]]:
        """Парсинг XML ответа от Яндекс API"""
        results = []
        
        try:
            # Логируем начало XML для отладки
            self.logger.info(f"Парсинг XML (первые 500 символов): {xml_content[:500]}")
            
            root = ET.fromstring(xml_content)
            
            # Проверяем наличие ошибки в ответе
            error_elem = root.find('.//error')
            if error_elem is not None:
                error_msg = error_elem.text or "Неизвестная ошибка"
                self.logger.warning(f"Яндекс API вернул ошибку: {error_msg}")
                return []
            
            # Ищем группы результатов по правильному пути
            groups = root.findall('.//response/results/grouping/group')
            self.logger.info(f"Найдено групп в XML: {len(groups)}")
            
            for group in groups:
                # Получаем документ из группы
                doc = group.find('doc')
                if doc is not None:
                    # Извлекаем данные документа
                    title_elem = doc.find('title')
                    url_elem = doc.find('url')
                    headline_elem = doc.find('headline')
                    
                    if title_elem is not None and url_elem is not None:
                        # Очищаем заголовок от тегов выделения <hlword>
                        title = self._clean_highlighted_text(title_elem.text or "")
                        url = url_elem.text or ""
                        
                        # Используем headline как основной сниппет, или пытаемся passages
                        snippet = ""
                        if headline_elem is not None and headline_elem.text:
                            snippet = self._clean_highlighted_text(headline_elem.text)
                        else:
                            # Пробуем получить passages
                            passages = doc.findall('passages/passage')
                            snippet_parts = []
                            for passage in passages:
                                if passage.text:
                                    clean_passage = self._clean_highlighted_text(passage.text.strip())
                                    snippet_parts.append(clean_passage)
                            snippet = " ... ".join(snippet_parts) if snippet_parts else ""
                        
                        # Если всё ещё нет сниппета, используем заголовок
                        if not snippet:
                            snippet = title
                        
                        # Определяем источник
                        domain_elem = doc.find('domain')
                        source = domain_elem.text if domain_elem is not None else self._extract_domain(url)
                        
                        # Добавляем результат
                        results.append({
                            'title': title,
                            'url': url,
                            'snippet': snippet,
                            'source': f'Яндекс.Поиск ({source})',
                            'published_date': None,
                            'relevance_score': 1.0,
                            'cached_url': None  # Будет заполнен позже если нужно
                        })
                        
                        self.logger.info(f"Добавлен результат: {title[:50]}...")
                            
        except ET.ParseError as e:
            self.logger.error(f"Ошибка парсинга XML от Яндекс API: {e}")
            self.logger.error(f"Содержимое XML: {xml_content[:1000]}")
        except Exception as e:
            self.logger.error(f"Общая ошибка парсинга Яндекс API: {e}")
        
        self.logger.info(f"Итого распознано результатов: {len(results)}")
        
        # НОВОЕ: Извлекаем полный контент для топ результатов
        if self.content_extraction and results:
            self.logger.info("Начинаем извлечение полного контента для улучшения результатов")
            results = self._enhance_results_with_content(results)
        
        return results
    
    def _clean_highlighted_text(self, text: str) -> str:
        """Очистка текста от тегов выделения Яндекса"""
        if not text:
            return ""
        
        # Удаляем теги <hlword> и </hlword>
        import re
        cleaned = re.sub(r'</?hlword[^>]*>', '', text)
        # Убираем лишние пробелы
        cleaned = re.sub(r'\s+', ' ', cleaned).strip()
        return cleaned
    
    def _search_programming_sites(self, query: str, max_results: int) -> List[Dict[str, Any]]:
        """Специализированный поиск по IT-сайтам через Яндекс API"""
        results = []
        
        # Добавляем site: фильтры для IT-сайтов
        site_queries = []
        for site in self.russian_tech_sites[:3]:  # Ограничиваем количество сайтов
            site_queries.append(f"{query} site:{site}")
        
        for site_query in site_queries:
            try:
                site_results = self._search_yandex_api(site_query, 2)
                results.extend(site_results)
                
                if len(results) >= max_results:
                    break
                    
                time.sleep(0.5)  # Небольшая задержка между запросами
                
            except Exception as e:
                self.logger.error(f"Ошибка поиска по IT-сайтам: {e}")
                continue
        
        return results[:max_results]
    
    def _search_news_sites(self, query: str, max_results: int) -> List[Dict[str, Any]]:
        """Специализированный поиск по новостным сайтам через Яндекс API"""
        results = []
        
        # Добавляем site: фильтры для новостных сайтов
        site_queries = []
        for site in self.russian_news_sites[:4]:  # Ограничиваем количество сайтов
            site_queries.append(f"{query} site:{site}")
        
        for site_query in site_queries:
            try:
                site_results = self._search_yandex_api(site_query, 2)
                results.extend(site_results)
                
                if len(results) >= max_results:
                    break
                    
                time.sleep(0.5)  # Небольшая задержка между запросами
                
            except Exception as e:
                self.logger.error(f"Ошибка поиска по новостным сайтам: {e}")
                continue
        
        return results[:max_results]
    
    def _is_russian_content(self, title: str, snippet: str) -> bool:
        """Проверка на русскоязычный контент"""
        text = f"{title} {snippet}".lower()
        
        # Проверяем наличие кириллических символов
        cyrillic_count = sum(1 for char in text if '\u0400' <= char <= '\u04ff')
        total_letters = sum(1 for char in text if char.isalpha())
        
        if total_letters == 0:
            return True  # Если нет букв, пропускаем
        
        # Если более 30% символов - кириллица, считаем русскоязычным
        cyrillic_ratio = cyrillic_count / total_letters
        return cyrillic_ratio > 0.3
    
    def _extract_domain(self, url: str) -> str:
        """Извлечение домена из URL"""
        try:
            from urllib.parse import urlparse
            parsed = urlparse(url)
            return parsed.netloc.replace('www.', '')
        except:
            return "unknown"
    
    def search_wikipedia(self, query: str, max_results: int = 5) -> List[Dict[str, Any]]:
        """Поиск в русской Википедии через Яндекс API"""
        wikipedia_query = f"{query} site:ru.wikipedia.org"
        
        try:
            results = self._search_yandex_api(wikipedia_query, max_results)
            
            # Обновляем источник для результатов из Википедии
            for result in results:
                result['source'] = 'Яндекс.Поиск (Википедия)'
            
            return results
            
        except Exception as e:
            self.logger.error(f"Ошибка поиска в Википедии через Яндекс API: {e}")
            return []
    
    def _enhance_results_with_content(self, results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Улучшаем результаты поиска извлечением полного контента"""
        
        if not results:
            return results
        
        # Обрабатываем только топ результаты
        top_results = results[:self.extract_for_top_results]
        enhanced_results = []
        
        self.logger.info(f"Извлекаем контент для {len(top_results)} топ результатов")
        
        # Используем ThreadPoolExecutor для параллельной обработки
        with ThreadPoolExecutor(max_workers=3) as executor:
            future_to_result = {
                executor.submit(self._extract_content_for_result, result): result 
                for result in top_results
            }
            
            for future in as_completed(future_to_result, timeout=15):
                original_result = future_to_result[future]
                try:
                    enhanced_result = future.result()
                    enhanced_results.append(enhanced_result)
                    
                    # Логируем результат
                    snippet_len = len(enhanced_result.get('snippet', ''))
                    self.logger.info(f"Контент извлечен: {enhanced_result.get('title', '')[:50]}... ({snippet_len} символов)")
                    
                except Exception as e:
                    self.logger.warning(f"Не удалось извлечь контент для {original_result.get('url', '')}: {e}")
                    enhanced_results.append(original_result)
        
        # Добавляем оставшиеся результаты без извлечения контента
        if len(results) > self.extract_for_top_results:
            enhanced_results.extend(results[self.extract_for_top_results:])
        
        return enhanced_results
    
    def _extract_content_for_result(self, result: Dict[str, Any]) -> Dict[str, Any]:
        """Извлекает полный контент для одного результата"""
        
        url = result.get('url', '')
        if not url:
            return result
        
        try:
            # Загружаем страницу
            response = requests.get(url, headers=self.headers, timeout=self.content_timeout)
            response.raise_for_status()
            
            # Извлекаем основной текст
            content = self._extract_main_content(response.text)
            
            if content and len(content) > len(result.get('snippet', '')):
                # Заменяем короткий сниппет на полный контент
                result['snippet'] = content[:self.max_content_length]
                result['content_extracted'] = True
                self.logger.debug(f"Контент извлечен для {url}: {len(content)} символов -> {len(result['snippet'])} символов")
            else:
                result['content_extracted'] = False
                self.logger.debug(f"Контент не улучшен для {url}")
                
        except Exception as e:
            self.logger.warning(f"Ошибка извлечения контента из {url}: {e}")
            result['content_extracted'] = False
        
        return result
    
    def _extract_main_content(self, html: str) -> str:
        """Извлекает основной текст из HTML без внешних библиотек"""
        
        if not html:
            return ""
        
        try:
            # Простой парсер HTML без внешних зависимостей
            content = html
            
            # Удаляем скрипты и стили
            content = re.sub(r'<script[^>]*>.*?</script>', '', content, flags=re.DOTALL | re.IGNORECASE)
            content = re.sub(r'<style[^>]*>.*?</style>', '', content, flags=re.DOTALL | re.IGNORECASE)
            
            # Удаляем комментарии
            content = re.sub(r'<!--.*?-->', '', content, flags=re.DOTALL)
            
            # Ищем основной контент в типичных тегах
            main_patterns = [
                r'<article[^>]*>(.*?)</article>',
                r'<main[^>]*>(.*?)</main>', 
                r'<div[^>]*class="[^"]*content[^"]*"[^>]*>(.*?)</div>',
                r'<div[^>]*class="[^"]*article[^"]*"[^>]*>(.*?)</div>',
                r'<div[^>]*class="[^"]*text[^"]*"[^>]*>(.*?)</div>',
                r'<div[^>]*class="[^"]*post[^"]*"[^>]*>(.*?)</div>',
            ]
            
            extracted_content = ""
            for pattern in main_patterns:
                matches = re.findall(pattern, content, flags=re.DOTALL | re.IGNORECASE)
                if matches:
                    extracted_content = matches[0]
                    break
            
            # Если специфичные теги не найдены, берем весь body
            if not extracted_content:
                body_match = re.search(r'<body[^>]*>(.*?)</body>', content, flags=re.DOTALL | re.IGNORECASE)
                if body_match:
                    extracted_content = body_match.group(1)
                else:
                    extracted_content = content
            
            # Очищаем от HTML тегов
            text = re.sub(r'<[^>]+>', ' ', extracted_content)
            
            # Очищаем от лишних пробелов и переносов
            text = re.sub(r'\s+', ' ', text).strip()
            
            # Удаляем служебные части (навигация, реклама, подвал)
            text = self._clean_service_content(text)
            
            return text
            
        except Exception as e:
            self.logger.warning(f"Ошибка парсинга HTML: {e}")
            return ""
    
    def _clean_service_content(self, text: str) -> str:
        """Очищает текст от служебного контента"""
        
        if not text:
            return ""
        
        # Служебные фразы, которые нужно удалить
        service_patterns = [
            r'Политика конфиденциальности',
            r'Пользовательское соглашение', 
            r'Подписаться на рассылку',
            r'Следите за нами в',
            r'Все права защищены',
            r'© \d{4}',
            r'Реклама',
            r'Партнерские материалы',
            r'читать далее',
            r'подробнее',
            r'Загрузить еще',
            r'Cookie',
            r'согласие на обработку',
            r'нажимая.*соглашаетесь'
        ]
        
        cleaned = text
        for pattern in service_patterns:
            cleaned = re.sub(pattern, '', cleaned, flags=re.IGNORECASE)
        
        # Убираем короткие фрагменты (меньше 10 символов)
        sentences = cleaned.split('.')
        meaningful_sentences = [s.strip() for s in sentences if len(s.strip()) > 10]
        
        return '. '.join(meaningful_sentences[:15])  # Максимум 15 предложений

    def get_stats(self) -> Dict[str, Any]:
        """Получение статистики работы поисковика"""
        return {
            'provider': 'Яндекс.Поиск API',
            'enabled': self.enabled,
            'api_configured': bool(self.api_key and self.folder_id),
            'supported_features': [
                'Русскоязычный поиск',
                'IT-ресурсы',
                'Новостные сайты', 
                'Википедия',
                'Высокая релевантность',
                'Извлечение полного контента'  # Новая функция!
            ]
        }