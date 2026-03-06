from telebot import TeleBot, types
import os
from dotenv import load_dotenv
from Conversation import convert_currency, parse_currency_command
from weather import get_weather, format_weather_message
from translate import get_word_definition, translate_text, format_dictionary_message
from todo import *


load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")
WEATHER_TOKEN = os.getenv("OPENWEATHER_TOKEN")


bot = TeleBot(BOT_TOKEN)


# хранилище состояний пользователей
user_states = {}

# Главное меню
def get_main_menu():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    btn1 = types.KeyboardButton('💱 Конвертер валют')
    btn2 = types.KeyboardButton('🌤 Погода')
    btn3 = types.KeyboardButton('📖 Словарь')
    btn4 = types.KeyboardButton('✅ Задачи')
    markup.add(btn1, btn2, btn3, btn4)
    return markup


# Меню задач
def show_todo_menu(message):
    user_id = message.from_user.id
    user_states[user_id] = 'todo_menu'

    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    btn1 = types.KeyboardButton('➕ Добавить задачу')
    btn2 = types.KeyboardButton('📋 Мои задачи')
    btn3 = types.KeyboardButton('✔️ Отметить выполненной')
    btn4 = types.KeyboardButton('🗑 Удалить задачу')
    btn5 = types.KeyboardButton('🔙 Главное меню')
    markup.add(btn1, btn2, btn3, btn4, btn5)

    bot.send_message(
        message.chat.id,
        "✅ Управление задачами\n\n"
        "Выберите действие:",
        reply_markup=markup
    )


# Команда /start
@bot.message_handler(commands=['start'])
def start_message(message):
    user_id = message.from_user.id
    if user_id not in user_todos:
        user_todos[user_id] = []

    welcome_text = (
        f"Привет, {message.from_user.first_name}!\n\n"
        "Я многофункциональный бот с возможностями:\n\n"
        "💱 Конвертер валют - конвертация между валютами\n"
        "🌤 Погода - прогноз погоды по городу\n"
        "📖 Словарь - перевод слов и фраз\n"
        "✅ Задачи - управление списком дел\n\n"
        "Выберите функцию из меню ниже:"
    )
    bot.send_message(message.chat.id, welcome_text, reply_markup=get_main_menu())


# Команда /help
@bot.message_handler(commands=['help'])
def help_message(message):
    help_text = (
        "📋 Доступные функции:\n\n"
        "💱 Конвертер валют:\n"
        "Формат: 100 USD TO EUR\n\n"
        "🌤 Погода:\n"
        "Просто введите название города\n\n"
        "📖 Словарь:\n"
        "Введите слово или фразу для перевода\n\n"
        "✅ Задачи:\n"
        "Добавляйте, просматривайте и удаляйте задачи"
    )
    bot.send_message(message.chat.id, help_text, reply_markup=get_main_menu())


# Обработчик кнопок главного меню
@bot.message_handler(func=lambda message: message.text in ['💱 Конвертер валют', '🌤 Погода', '📖 Словарь', '✅ Задачи'])
def handle_menu(message):
    user_id = message.from_user.id

    if message.text == '💱 Конвертер валют':
        user_states[user_id] = 'currency'
        bot.send_message(
            message.chat.id,
            "💱 Конвертер валют\n\n"
            "Введите сумму и валюты в формате:\n"
            "100 USD TO EUR\n\n"
            "Поддерживаемые валюты: UZS, USD, EUR, RUB, GBP, JPY, CNY и другие"
        )

    elif message.text == '🌤 Погода':
        user_states[user_id] = 'weather'
        bot.send_message(
            message.chat.id,
            "🌤 Прогноз погоды\n\n"
            "Введите название города:"
        )

    elif message.text == '📖 Словарь':
        user_states[user_id] = 'dictionary'
        bot.send_message(
            message.chat.id,
            "📖 Словарь и переводчик\n\n"
            "Введите слово для определения (на английском)\n"
            "или фразу для перевода на английский:"
        )

    elif message.text == '✅ Задачи':
        show_todo_menu(message)


@bot.message_handler(
    func=lambda message: message.text in ['➕ Добавить задачу', '📋 Мои задачи', '✔️ Отметить выполненной',
                                          '🗑 Удалить задачу'])
def handle_todo_menu(message):
    user_id = message.from_user.id

    if message.text == '➕ Добавить задачу':
        user_states[user_id] = 'todo_add'
        bot.send_message(
            message.chat.id,
            "➕ Добавление задачи\n\n"
            "Введите текст новой задачи:"
        )

    elif message.text == '📋 Мои задачи':
        todos = get_todos(user_id)
        message_text = format_todos_message(todos)
        bot.send_message(message.chat.id, message_text)

    elif message.text == '✔️ Отметить выполненной':
        todos = get_todos(user_id)
        if not todos:
            bot.send_message(message.chat.id, "У вас нет задач!")
        else:
            user_states[user_id] = 'todo_toggle'
            bot.send_message(
                message.chat.id,
                "✔️ Отметить задачу\n\n"
                f"{format_todos_message(todos)}\n\n"
                "Введите номер задачи:"
            )

    elif message.text == '🗑 Удалить задачу':
        todos = get_todos(user_id)
        if not todos:
            bot.send_message(message.chat.id, "У вас нет задач!")
        else:
            user_states[user_id] = 'todo_delete'
            bot.send_message(
                message.chat.id,
                "🗑 Удаление задачи\n\n"
                f"{format_todos_message(todos)}\n\n"
                "Введите номер задачи для удаления:"
            )


# Обработчик текстовых сообщений для всех функций
@bot.message_handler(func=lambda message: True)
def handle_text(message):
    user_id = message.from_user.id
    state = user_states.get(user_id, None)

    # Обработка кнопки "Главное меню"
    if message.text == '🔙 Главное меню':
        user_states[user_id] = None
        bot.send_message(message.chat.id, "Главное меню:", reply_markup=get_main_menu())
        return

    # Конвертер валют
    if state == 'currency':
        amount, from_curr, to_curr = parse_currency_command(message.text)

        if amount and from_curr and to_curr:
            result, rate = convert_currency(amount, from_curr, to_curr)

            if result:
                response = (
                    f"💱 Результат конвертации:\n\n"
                    f"{amount:,.2f} {from_curr} = {result:,.2f} {to_curr}\n\n"
                    f"Курс: 1 {from_curr} = {rate:.4f} {to_curr}\n"
                    f"Время: {datetime.now().strftime('%d.%m.%Y %H:%M')}"
                )
                bot.send_message(message.chat.id, response)
            else:
                bot.send_message(
                    message.chat.id,
                    "Ошибка при конвертации. Проверьте правильность кодов валют.\n\n"
                    "Пример: 100 USD TO EUR"
                )
        else:
            bot.send_message(
                message.chat.id,
                "Неверный формат. Используйте:\n"
                "100 USD TO EUR"
            )
        return

    # Погода
    if state == 'weather':
        city = message.text.strip()
        bot.send_message(message.chat.id, "Получаю данные о погоде...")

        weather_data = get_weather(city)

        if weather_data:
            response = format_weather_message(weather_data)
            bot.send_message(message.chat.id, response)
        else:
            bot.send_message(
                message.chat.id,
                f"Не удалось получить погоду для города '{city}'.\n"
                "Проверьте правильность названия города."
            )
        return

    # Словарь и переводчик
    if state == 'dictionary':
        text = message.text.strip()
        bot.send_message(message.chat.id, "Ищу информацию...")

        # Если одно слово TO английском - ищем определение
        if len(text.split()) == 1 and text.isalpha() and text.isascii():
            word_data = get_word_definition(text.lower())

            if word_data:
                response = format_dictionary_message(word_data)
                bot.send_message(message.chat.id, response)
            else:
                # Если не нашли определение, пробуем перевести
                translation, _ = translate_text(text, 'ru')
                if translation:
                    bot.send_message(
                        message.chat.id,
                        f"📖 Перевод:\n\n{text} → {translation}"
                    )
                else:
                    bot.send_message(
                        message.chat.id,
                        f"Не удалось найти информацию о слове '{text}'"
                    )
        else:
            # Переводим фразу
            translation, _ = translate_text(text, 'en')

            if translation:
                bot.send_message(
                    message.chat.id,
                    f"📖 Перевод на английский:\n\n{text}\n\n→ {translation}"
                )
            else:
                bot.send_message(
                    message.chat.id,
                    "Не удалось выполнить перевод. Попробуйте еще раз."
                )
        return

    # Добавление задачи
    if state == 'todo_add':
        task_text = message.text.strip()
        if task_text:
            task = add_todo(user_id, task_text)
            bot.send_message(
                message.chat.id,
                f"✅ Задача добавлена!\n\n"
                f"#{task['id']}: {task['text']}\n"
                f"Создана: {task['created_at']}"
            )
            user_states[user_id] = 'todo_menu'
        else:
            bot.send_message(message.chat.id, "Задача не может быть пустой!")
        return

    # Отметить задачу выполненной
    if state == 'todo_toggle':
        try:
            task_id = int(message.text.strip())
            if toggle_todo(user_id, task_id):
                bot.send_message(
                    message.chat.id,
                    f"✅ Статус задачи #{task_id} изменен!"
                )
                user_states[user_id] = 'todo_menu'
            else:
                bot.send_message(message.chat.id, "Задача не найдена!")
        except ValueError:
            bot.send_message(message.chat.id, "Введите корректный номер задачи!")
        return

    # Удаление задачи
    if state == 'todo_delete':
        try:
            task_id = int(message.text.strip())
            if delete_todo(user_id, task_id):
                bot.send_message(
                    message.chat.id,
                    f"🗑 Задача #{task_id} удалена!"
                )
                user_states[user_id] = 'todo_menu'
            else:
                bot.send_message(message.chat.id, "Задача не найдена!")
        except ValueError:
            bot.send_message(message.chat.id, "Введите корректный номер задачи!")
        return

    # Если состояние не установлено, показываем главное меню
    if not state:
        bot.send_message(
            message.chat.id,
            "Выберите функцию из меню:",
            reply_markup=get_main_menu()
        )


bot.infinity_polling()
