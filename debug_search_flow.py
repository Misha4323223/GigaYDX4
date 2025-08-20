#!/usr/bin/env python3
"""
Скрипт для глубокой диагностики проблемы с поиском через Яндекс и GigaChat
"""
import logging
import json
from yandex_search_provider import YandexSearchProvider
from pimashin_api_client import PimashinAPIClient
from search_service import SearchService
from semantic_analyzer import SemanticAnalyzer
from gigachat_model import GigaChatModel

def setup_logging():
    """Настройка детального логирования"""
    logging.basicConfig(
        level=logging.DEBUG,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('debug_search_flow.log'),
            logging.StreamHandler()
        ]
    )

def test_yandex_search_direct():
    """Тестируем Яндекс поиск напрямую"""
    print("\n🔍 === ТЕСТ 1: Яндекс поиск напрямую ===")
    
    provider = YandexSearchProvider()
    if not provider.enabled:
        print("❌ Яндекс провайдер не активен - нет API ключей")
        return None
    
    # Тестируем прямой запрос
    query = "саммит Трамп Путин Аляска 2025 итоги"
    print(f"Запрос: {query}")
    
    results = provider.search_russian_content(query, max_results=5)
    
    print(f"Получено результатов: {len(results)}")
    for i, result in enumerate(results, 1):
        print(f"\n{i}. Заголовок: {result.get('title', '')[:100]}")
        print(f"   URL: {result.get('url', '')}")
        print(f"   Сниппет: {result.get('snippet', '')[:150]}")
        print(f"   Источник: {result.get('source', '')}")
    
    return results

def test_pimashin_client():
    """Тестируем PimashinAPI клиент"""
    print("\n🔄 === ТЕСТ 2: PimashinAPI клиент ===")
    
    client = PimashinAPIClient()
    if not client.is_available():
        print("❌ PimashinAPI клиент недоступен")
        return None
    
    query = "саммит Трамп Путин Аляска 2025 итоги"
    print(f"Запрос: {query}")
    
    results = client.search(query, category='web', max_results=5)
    print(f"Получено объектов результатов: {len(results)}")
    
    if results:
        formatted = client.format_results_for_display(results, "тестовый поиск")
        print(f"\nФорматированные результаты ({len(formatted)} символов):")
        print(formatted[:500] + "..." if len(formatted) > 500 else formatted)
    
    return results

def test_search_service():
    """Тестируем SearchService"""
    print("\n🎯 === ТЕСТ 3: SearchService ===")
    
    search_service = SearchService()
    analyzer = SemanticAnalyzer()
    
    query = "О чём договорились трамп и путин на саммите на аляске 2025г?"
    print(f"Запрос: {query}")
    
    # Семантический анализ
    analysis = analyzer.analyze(query)
    print(f"Тип запроса: {analysis.request_type}")
    print(f"Ключевые слова: {analysis.keywords}")
    
    # Поиск через сервис
    search_result = search_service.search(query, analysis, {})
    
    if isinstance(search_result, dict):
        print(f"Результат поиска: {search_result.get('total_results', 0)} найдено")
        if search_result.get('error'):
            print(f"Ошибка: {search_result['error']}")
        
        results = search_result.get('results', [])
        if results:
            print(f"Первый результат: {results[0].title if hasattr(results[0], 'title') else 'Неизвестный формат'}")
    
    return search_result

def test_gigachat_integration():
    """Тестируем интеграцию с GigaChat"""
    print("\n🤖 === ТЕСТ 4: GigaChat интеграция ===")
    
    try:
        gigachat = GigaChatModel()
        if not gigachat.model_loaded:
            print("❌ GigaChat не загружен - нет API ключа")
            return None
        
        # Тестируем подготовку сообщений с результатами поиска
        user_message = "О чём договорились трамп и путин на саммите на аляске 2025г?"
        
        # Эмулируем результаты поиска
        fake_search_result = {
            'query': 'саммит Трамп Путин Аляска 2025',
            'results': [
                {
                    'title': 'Тестовый результат о саммите',
                    'snippet': 'На Аляске состоялся важный саммит между лидерами...',
                    'source': 'Яндекс.Поиск (test.ru)',
                    'url': 'https://test.ru/summit'
                }
            ],
            'total_results': 1,
            'category': 'news'
        }
        
        # Тестируем подготовку сообщений
        messages = gigachat._prepare_search_control_messages(
            user_message, 
            chat_history=[], 
            search_result=fake_search_result
        )
        
        print(f"Подготовлено сообщений: {len(messages)}")
        for i, msg in enumerate(messages, 1):
            print(f"\nСообщение {i} ({msg['role']}):")
            content = msg['content'][:300]
            print(f"   Содержание: {content}{'...' if len(msg['content']) > 300 else ''}")
        
        # Тестируем форматирование результатов
        formatted = gigachat._format_search_results_for_gigachat(fake_search_result)
        print(f"\nФорматированные результаты для GigaChat ({len(formatted)} символов):")
        print(formatted[:400] + "..." if len(formatted) > 400 else formatted)
        
        return messages
        
    except Exception as e:
        print(f"❌ Ошибка тестирования GigaChat: {e}")
        return None

def analyze_problem():
    """Анализируем проблему на основе тестов"""
    print("\n📊 === АНАЛИЗ ПРОБЛЕМЫ ===")
    
    # Проверяем API ключи
    import os
    yandex_api_key = os.environ.get("YANDEX_API_KEY")
    yandex_folder_id = os.environ.get("YANDEX_FOLDER_ID") 
    gigachat_key = os.environ.get("GIGACHAT_API_KEY")
    
    print(f"YANDEX_API_KEY: {'✅ Есть' if yandex_api_key else '❌ Нет'}")
    print(f"YANDEX_FOLDER_ID: {'✅ Есть' if yandex_folder_id else '❌ Нет'}")
    print(f"GIGACHAT_API_KEY: {'✅ Есть' if gigachat_key else '❌ Нет'}")

def main():
    """Главная функция диагностики"""
    setup_logging()
    
    print("🚀 ДИАГНОСТИКА ПРОБЛЕМЫ С ПОИСКОМ ЧЕРЕЗ ЯНДЕКС И GIGACHAT")
    print("=" * 70)
    
    analyze_problem()
    
    # Проводим тесты по порядку
    yandex_results = test_yandex_search_direct()
    pimashin_results = test_pimashin_client() 
    search_service_result = test_search_service()
    gigachat_messages = test_gigachat_integration()
    
    # Выводы
    print("\n🎯 === ВЫВОДЫ ===")
    
    if yandex_results:
        print("✅ Яндекс API работает и возвращает данные")
    else:
        print("❌ Проблема в Яндекс API или отсутствуют ключи")
    
    if pimashin_results:
        print("✅ PimashinAPI клиент работает")
    else:
        print("❌ Проблема в PimashinAPI клиенте")
    
    if search_service_result and search_service_result.get('results'):
        print("✅ SearchService находит результаты")
    else:
        print("❌ SearchService не возвращает результаты")
    
    if gigachat_messages:
        print("✅ GigaChat правильно подготавливает сообщения")
        
        # Проверяем, есть ли результаты поиска в сообщениях
        has_search_data = any('РЕЗУЛЬТАТЫ ЯНДЕКС.ПОИСК' in msg.get('content', '') 
                             for msg in gigachat_messages)
        
        if has_search_data:
            print("✅ Результаты поиска включены в промпт GigaChat")
        else:
            print("❌ Результаты поиска НЕ попадают в промпт GigaChat")
    else:
        print("❌ Проблема в подготовке сообщений для GigaChat")

if __name__ == "__main__":
    main()