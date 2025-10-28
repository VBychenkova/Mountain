import os
import subprocess
import sys


def test_environment_variables():
    """Тестируем загрузку переменных окружения"""

    print("🧪 Тестирование переменных окружения")

    # Тест 1: Проверяем загрузку из .env файла
    print("\n1. Тест загрузки из .env файла:")
    from dotenv import load_dotenv
    load_dotenv()

    variables = ['FSTR_DB_HOST', 'FSTR_DB_PORT', 'FSTR_DB_LOGIN', 'FSTR_DB_PASS']
    for var in variables:
        value = os.getenv(var)
        print(f"   {var}: {value if value else 'NOT SET'}")

    # Тест 2: Проверяем работу Database класса
    print("\n2. Тест инициализации Database:")
    try:
        from app.database import Database
        db = Database()
        print("   ✅ Database успешно инициализирован")
    except Exception as e:
        print(f"   ❌ Ошибка: {e}")

    # Тест 3: Проверяем системные переменные окружения
    print("\n3. Тест системных переменных окружения:")
    # Устанавливаем временные переменные
    test_env = {
        'FSTR_DB_HOST': 'test_host',
        'FSTR_DB_PORT': '9999',
        'FSTR_DB_LOGIN': 'test_user',
        'FSTR_DB_PASS': 'test_pass'
    }

    for key, value in test_env.items():
        os.environ[key] = value

    # Перезагружаем модуль чтобы применить изменения
    import importlib
    import app.database
    importlib.reload(app.database)

    from app.database import Database
    db_test = Database()


if __name__ == "__main__":
    test_environment_variables()