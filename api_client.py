"""
Модуль для работы с API валют
Обрабатывает HTTP запросы к open.er-api.com
"""

import requests
from datetime import datetime
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


def get_currency_rates(base: str) -> dict:
    """
    Получает курсы валют из API для указанной базовой валюты
    
    Args:
        base: код базовой валюты (например, "USD")
        
    Returns:
        dict с курсами валют или None в случае ошибки
    """
    url = f"https://open.er-api.com/v6/latest/{base}"
    
    try:
        response = requests.get(url, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            return {
                "base": base,
                "rates": data.get("rates", {}),
                "last_update": datetime.now().isoformat()
            }
        else:
            print(f"Ошибка: не удалось получить данные. Код ответа: {response.status_code}")
            if response.status_code == 404:
                print(f"Валюта '{base}' не найдена.")
            elif response.status_code == 429:
                print("Превышен лимит запросов. Попробуйте позже.")
            elif response.status_code >= 500:
                print("Ошибка на стороне сервера. Попробуйте позже.")
            else:
                print(f"Неизвестная ошибка: {response.status_code}")
            return None
            
    except requests.exceptions.SSLError as e:
        print(f"Ошибка SSL при подключении к API для {base}.")
        print("Попытка подключения без проверки SSL сертификата...")
        try:
            response = requests.get(url, timeout=10, verify=False)
            
            if response.status_code == 200:
                data = response.json()
                return {
                    "base": base,
                    "rates": data.get("rates", {}),
                    "last_update": datetime.now().isoformat()
                }
            else:
                print(f"Ошибка: не удалось получить данные. Код ответа: {response.status_code}")
                return None
        except Exception as retry_error:
            print(f"Не удалось подключиться даже без проверки SSL: {retry_error}")
            return None
            
    except requests.exceptions.RequestException as e:
        print(f"Ошибка подключения к API: {e}")
        return None

