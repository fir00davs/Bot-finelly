import os
import requests


def convert_currency(amount, from_currency, to_currency):
    # Конвертация валют
    try:
        api_key = os.environ.get('EXCHANGE_RATE_API_KEY', '')

        if api_key:
            url = f"https://v6.exchangerate-api.com/v6/{api_key}/pair/{from_currency}/{to_currency}/{amount}"
        else:
            url = f"https://api.exchangerate-api.com/v4/latest/{from_currency}"

        response = requests.get(url, timeout=5)
        data = response.json()

        if api_key and 'conversion_result' in data:
            result = data['conversion_result']
            rate = data['conversion_rate']
            return result, rate
        elif 'rates' in data and to_currency in data['rates']:
            rate = data['rates'][to_currency]
            result = amount * rate
            return result, rate
        else:
            return None, None

    except:
        return None, None


def parse_currency_command(text):
    # Парсинг команды конвертации валют
    try:
        text = text.upper().strip()

        text = text.replace(' TO ', ' ')

        parts = text.split()
        if len(parts) >= 3:
            amount = float(parts[0])
            from_curr = parts[1]
            to_curr = parts[2]
            return amount, from_curr, to_curr
        return None, None, None
    except:
        return None, None, None
