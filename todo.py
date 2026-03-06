from datetime import datetime

# Хранилище для todo
user_todos = {}


def add_todo(user_id, task_text):
    # Добавление новой задачи
    if user_id not in user_todos:
        user_todos[user_id] = []

    task = {
        'id': len(user_todos[user_id]) + 1,
        'text': task_text,
        'completed': False,
        'created_at': datetime.now().strftime('%d.%m.%Y %H:%M')
    }
    user_todos[user_id].append(task)
    return task


def get_todos(user_id):
    # Получение всех задач пользователя
    if user_id not in user_todos:
        user_todos[user_id] = []
    return user_todos[user_id]


def toggle_todo(user_id, task_id):
    # Переключение статуса задачи
    if user_id in user_todos:
        for task in user_todos[user_id]:
            if task['id'] == task_id:
                task['completed'] = not task['completed']
                return True
    return False


def delete_todo(user_id, task_id):
    # Удаление задачи
    if user_id in user_todos:
        user_todos[user_id] = [t for t in user_todos[user_id] if t['id'] != task_id]
        return True
    return False


def format_todos_message(todos):
    # Форматирование списка задач
    if not todos:
        return "📋 Список задач пуст\n\nДобавьте новую задачу!"

    message = "📋 Ваши задачи:\n\n"

    active_tasks = [t for t in todos if not t['completed']]
    completed_tasks = [t for t in todos if t['completed']]

    if active_tasks:
        message += "🔵 Активные:\n"
        for task in active_tasks:
            message += f"  {task['id']}. {task['text']}\n"
        message += "\n"

    if completed_tasks:
        message += "✅ Выполненные:\n"
        for task in completed_tasks:
            message += f"  {task['id']}. ~~{task['text']}~~\n"
        message += "\n"

    message += f"Всего задач: {len(todos)}\n"
    message += f"Активных: {len(active_tasks)}, Выполнено: {len(completed_tasks)}"

    return message
