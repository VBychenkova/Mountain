import sqlite3


def check_database():
    conn = sqlite3.connect('mountain_passes.db')
    cursor = conn.cursor()

    # Проверяем таблицу перевалов
    cursor.execute("SELECT * FROM pereval_added")
    passes = cursor.fetchall()
    print("📊 Перевалы в базе:")
    for row in passes:
        print(f"ID: {row[0]}, Название: {row[2]}, Статус: {row[17]}")

    # Проверяем таблицу изображений
    cursor.execute("SELECT * FROM pereval_images")
    images = cursor.fetchall()
    print(f"\n🖼️ Изображений в базе: {len(images)}")

    conn.close()


if __name__ == "__main__":
    check_database()