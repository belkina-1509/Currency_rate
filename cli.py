"""
Модуль CLI интерфейса
Обрабатывает пользовательский ввод и валидацию
"""

from storage import BASE_CURRENCIES, load_currency_data, update_rates


def get_conversion_rates(data: dict) -> dict:
    """
    Получает словарь всех доступных валют для конвертации
    
    Args:
        data: данные о курсах валют
        
    Returns:
        dict где ключи - коды валют, значения - True (для валидации)
    """
    if "rates" not in data or not data["rates"]:
        return {}
    
    conversion_rates = {}
    
    for base in data["rates"]:
        conversion_rates[base] = True
        for currency in data["rates"][base].keys():
            conversion_rates[currency] = True
    
    return conversion_rates


def get_available_currencies(data: dict) -> set:
    """
    Получает множество всех доступных валют из данных
    
    Args:
        data: данные о курсах валют
        
    Returns:
        set с кодами валют
    """
    conversion_rates = get_conversion_rates(data)
    return set(conversion_rates.keys())


def validate_currency_code(currency_code: str, conversion_rates: dict) -> tuple[bool, str]:
    """
    Валидирует код валюты на основе conversion_rates.keys()
    
    Args:
        currency_code: код валюты для проверки
        conversion_rates: словарь доступных валют (ключи - коды валют)
        
    Returns:
        tuple (is_valid: bool, error_message: str)
    """
    if not currency_code:
        return False, "Код валюты не может быть пустым."
    
    currency_code = currency_code.upper().strip()
    
    if currency_code not in conversion_rates.keys():
        return False, f"Валюта '{currency_code}' не найдена. Используйте команду '3' для просмотра доступных валют."
    
    return True, ""


def show_base_currency_rates(base: str, data: dict) -> None:
    """
    Показывает курсы для указанной базовой валюты
    
    Args:
        base: код базовой валюты
        data: данные о курсах валют
    """
    if "rates" not in data or base not in data["rates"]:
        print(f"Курсы для валюты {base} не найдены.")
        return
    
    rates = data["rates"][base]
    target_currencies = ["RUB", "EUR", "GBP", "CNY"]
    
    print(f"\nКурсы валют относительно {base}:")
    print("-" * 40)
    
    for currency in target_currencies:
        if currency in rates:
            rate = rates[currency]
            print(f"1 {base} = {rate:.4f} {currency}")
        elif currency == base:
            print(f"1 {base} = 1.0000 {base}")
    
    print()


def convert_currency(amount: float, from_currency: str, to_currency: str, data: dict) -> None:
    """
    Конвертирует сумму из одной валюты в другую
    
    Args:
        amount: сумма для конвертации
        from_currency: исходная валюта
        to_currency: целевая валюта
        data: данные о курсах валют
    """
    if "rates" not in data:
        print("Данные о курсах валют отсутствуют.")
        return
    
    if from_currency == to_currency:
        print(f"{amount} {from_currency} = {amount} {to_currency}")
        return
    
    found_base = None
    from_rate = None
    to_rate = None
    
    for base in BASE_CURRENCIES:
        if base in data["rates"]:
            rates = data["rates"][base]
            
            if from_currency == base and to_currency in rates:
                found_base = base
                to_rate = rates[to_currency]
                break
            elif to_currency == base and from_currency in rates:
                found_base = base
                from_rate = rates[from_currency]
                break
            elif from_currency in rates and to_currency in rates:
                found_base = base
                from_rate = rates[from_currency]
                to_rate = rates[to_currency]
                break
    
    if found_base:
        if from_currency == found_base:
            result = amount * to_rate
            print(f"{amount} {from_currency} = {result:.4f} {to_currency}")
        elif to_currency == found_base:
            result = amount / from_rate
            print(f"{amount} {from_currency} = {result:.4f} {to_currency}")
        else:
            base_amount = amount / from_rate
            result = base_amount * to_rate
            print(f"{amount} {from_currency} = {result:.4f} {to_currency}")
    else:
        print(f"Не удалось найти курс для конвертации {from_currency} -> {to_currency}")
        print("Убедитесь, что обе валюты доступны в системе.")


def show_available_currencies(data: dict) -> None:
    """
    Показывает список доступных валют
    
    Args:
        data: данные о курсах валют
    """
    currencies = get_available_currencies(data)
    
    if not currencies:
        print("Данные о валютах отсутствуют.")
        return
    
    currencies_list = sorted(list(currencies))
    
    print("\nДоступные валюты:")
    print("-" * 40)
    for i, currency in enumerate(currencies_list, 1):
        print(f"{currency}", end="  ")
        if i % 10 == 0:
            print()
    print("\n")


def main():
    """
    Главная функция CLI приложения
    """
    print("=" * 50)
    print("Конвертер валют")
    print("=" * 50)
    
    data = load_currency_data()
    
    if not data or "rates" not in data:
        print("Ошибка: не удалось загрузить данные о курсах валют.")
        return
    
    conversion_rates = get_conversion_rates(data)
    
    while True:
        print("\nВыберите действие:")
        print("1. Показать курсы базовой валюты (USD, EUR, GBP, RUB, CNY)")
        print("2. Конвертировать валюту")
        print("3. Показать доступные валюты")
        print("4. Обновить курсы валют")
        print("5. Выход")
        
        choice = input("\nВаш выбор: ").strip()
        
        if choice == "1":
            print("\nВведите код базовой валюты (USD, EUR, GBP, RUB, CNY):")
            base = input().strip().upper()
            
            is_valid, error_msg = validate_currency_code(base, conversion_rates)
            if not is_valid:
                print(f"Ошибка: {error_msg}")
                continue
            
            if base in BASE_CURRENCIES:
                show_base_currency_rates(base, data)
            else:
                print(f"Ошибка: валюта '{base}' не входит в список базовых валют.")
                print(f"Доступные базовые валюты: {', '.join(BASE_CURRENCIES)}")
        
        elif choice == "2":
            print("\nВведите исходную валюту:")
            from_currency = input().strip().upper()
            
            is_valid, error_msg = validate_currency_code(from_currency, conversion_rates)
            if not is_valid:
                print(f"Ошибка: {error_msg}")
                continue
            
            print("Введите целевую валюту:")
            to_currency = input().strip().upper()
            
            is_valid, error_msg = validate_currency_code(to_currency, conversion_rates)
            if not is_valid:
                print(f"Ошибка: {error_msg}")
                continue
            
            print("Введите сумму для конвертации:")
            try:
                amount = float(input().strip().replace(",", "."))
                if amount < 0:
                    print("Ошибка: сумма должна быть положительным числом.")
                    continue
                convert_currency(amount, from_currency, to_currency, data)
            except ValueError:
                print("Ошибка: введите корректное число.")
        
        elif choice == "3":
            show_available_currencies(data)
            conversion_rates = get_conversion_rates(data)
        
        elif choice == "4":
            data = update_rates()
            conversion_rates = get_conversion_rates(data)
        
        elif choice == "5":
            print("До свидания!")
            break
        
        else:
            print("Ошибка: выберите действие от 1 до 5.")


if __name__ == "__main__":
    main()

