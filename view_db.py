import sqlite3


def view_database():
    conn = sqlite3.connect('mountain_passes.db')
    cursor = conn.cursor()

    print("=" * 50)
    print("📊 ПЕРЕВАЛЫ (pereval_added)")
    print("=" * 50)
    cursor.execute("SELECT * FROM pereval_added")
    passes = cursor.fetchall()

    # Покажем названия колонок
    cursor.execute("PRAGMA table_info(pereval_added)")
    columns = [col[1] for col in cursor.fetchall()]
    print("Колонки:", columns)
    print()

    for row in passes:
        print(f"ID: {row[0]}")
        print(f"  Название: {row[2]}")
        print(f"  Пользователь: {row[7]} {row[8]}")
        print(f"  Email: {row[6]}")
        print(f"  Координаты: {row[11]}, {row[12]}, {row[13]}м")
        print("-" * 30)

    print("\n🖼️ ИЗОБРАЖЕНИЯ (pereval_images)")
    print("=" * 50)
    cursor.execute("SELECT * FROM pereval_images")
    images = cursor.fetchall()

    for img in images:
        print(f"ID: {img[0]}, Перевал ID: {img[1]}, Название: {img[3]}")
        print(f"  Данные: {img[2][:50]}...")

    conn.close()


if __name__ == "__main__":
    view_database()