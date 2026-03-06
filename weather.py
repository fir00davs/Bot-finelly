import os
import requests
from datetime import datetime


def get_weather(city):
    # Получение погоды
    try:
        api_key = os.environ.get('OPENWEATHER_API_KEY', '')

        if not api_key:
            url = f"https://wttr.in/{city}?format=j1"
            response = requests.get(url, timeout=5)
            data = response.json()

            if 'current_condition' in data:
                current = data['current_condition'][0]
                weather_data = {
                    'temp': current['temp_C'],
                    'feels_like': current['FeelsLikeC'],
                    'description': current['weatherDesc'][0]['value'],
                    'humidity': current['humidity'],
                    'wind_speed': current['windspeedKmph'],
                    'city': city
                }
                return weather_data
        else:
            url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric&lang=ru"
            response = requests.get(url, timeout=5)
            data = response.json()

            if data.get('cod') == 200:
                weather_data = {
                    'temp': data['main']['temp'],
                    'feels_like': data['main']['feels_like'],
                    'description': data['weather'][0]['description'],
                    'humidity': data['main']['humidity'],
                    'wind_speed': data['wind']['speed'],
                    'city': data['name']
                }
                return weather_data

        return None
    except:
        return None


def format_weather_message(weather_data):
    # Вывод сообщения о погоде
    temp_emoji = "🌡️"
    if float(weather_data['temp']) < 0:
        temp_emoji = "❄️"
    elif float(weather_data['temp']) > 25:
        temp_emoji = "🔥"

    message = (
        f"🌤 Погода в городе {weather_data['city']}\n\n"
        f"{temp_emoji} Температура: {weather_data['temp']}°C\n"
        f"🤔 Ощущается как: {weather_data['feels_like']}°C\n"
        f"📝 Описание: {weather_data['description']}\n"
        f"💧 Влажность: {weather_data['humidity']}%\n"
        f"💨 Ветер: {weather_data['wind_speed']} м/с\n"
        f"🕐 Время: {datetime.now().strftime('%d.%m.%Y %H:%M')}"
    )
    return message
