import sqlite3

print("🔍 Проверка SQLite3...")

# Проверим версию
print(f"SQLite версия: {sqlite3.sqlite_version}")
print(f"Модуль sqlite3 версия: {sqlite3.version}")

# Простой тест
try:
    conn = sqlite3.connect(':memory:')
    cursor = conn.cursor()
    cursor.execute("CREATE TABLE test (id INTEGER, name TEXT)")
    cursor.execute("INSERT INTO test VALUES (1, 'success')")
    cursor.execute("SELECT * FROM test")
    result = cursor.fetchone()
    print(f"✅ SQLite работает: {result}")
    conn.close()
except Exception as e:
    print(f"❌ Ошибка: {e}")

print("✅ Проверка завершена!")