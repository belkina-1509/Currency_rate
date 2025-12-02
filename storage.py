"""
Модуль для работы с файловым хранилищем
Обрабатывает чтение и запись данных о курсах валют
"""

import json
import os
from datetime import datetime, timedelta
from api_client import get_currency_rates

BASE_CURRENCIES = ["USD", "EUR", "GBP", "RUB", "CNY"]
CACHE_FILE = "currency_rate.json"
CACHE_DURATION_HOURS = 24


def save_to_file(data: dict, path: str = "currency_rate.json") -> None:
    """
    Сохраняет данные о курсах валют в JSON файл
    
    Args:
        data: словарь с данными о курсах
        path: путь к файлу для сохранения
    """
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
    except Exception as e:
        print(f"Ошибка при сохранении файла: {e}")


def read_from_file(path: str = "currency_rate.json") -> dict:
    """
    Читает данные о курсах валют из JSON файла
    
    Args:
        path: путь к файлу
        
    Returns:
        dict с данными или None, если файл не найден или поврежден
    """
    try:
        if not os.path.exists(path):
            return None
            
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data
    except json.JSONDecodeError:
        print(f"Ошибка: файл {path} поврежден.")
        return None
    except Exception as e:
        print(f"Ошибка при чтении файла: {e}")
        return None


def is_cache_valid(file_path: str = "currency_rate.json") -> bool:
    """
    Проверяет, актуален ли кэш (не старше 24 часов)
    
    Args:
        file_path: путь к файлу кэша
        
    Returns:
        True, если кэш актуален, False - если нужно обновить
    """
    if not os.path.exists(file_path):
        return False
    
    try:
        file_time = datetime.fromtimestamp(os.path.getmtime(file_path))
        time_diff = datetime.now() - file_time
        
        if time_diff < timedelta(hours=CACHE_DURATION_HOURS):
            return True
        return False
    except Exception:
        return False


def load_currency_data() -> dict:
    """
    Загружает данные о курсах валют из кэша или API
    
    Returns:
        dict с данными о курсах валют
    """
    if is_cache_valid(CACHE_FILE):
        print("Загрузка данных из кэша...")
        data = read_from_file(CACHE_FILE)
        if data:
            return data
    
    print("Обновление курсов валют из API...")
    all_rates = {}
    
    for base in BASE_CURRENCIES:
        print(f"Загрузка курсов для {base}...")
        rates_data = get_currency_rates(base)
        if rates_data:
            all_rates[base] = rates_data["rates"]
    
    if all_rates:
        cache_data = {
            "last_update": datetime.now().isoformat(),
            "rates": all_rates
        }
        save_to_file(cache_data, CACHE_FILE)
        return cache_data
    
    return {}


def update_rates() -> dict:
    """
    Принудительно обновляет курсы валют из API
    
    Returns:
        dict с обновленными данными
    """
    print("Принудительное обновление курсов валют...")
    
    all_rates = {}
    
    for base in BASE_CURRENCIES:
        print(f"Загрузка курсов для {base}...")
        rates_data = get_currency_rates(base)
        if rates_data:
            all_rates[base] = rates_data["rates"]
    
    if all_rates:
        cache_data = {
            "last_update": datetime.now().isoformat(),
            "rates": all_rates
        }
        save_to_file(cache_data, CACHE_FILE)
        print("Курсы валют успешно обновлены!\n")
        return cache_data
    else:
        print("Не удалось обновить курсы валют.\n")
        return {}

