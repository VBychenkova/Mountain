import os
from dotenv import load_dotenv
import sqlite3
from datetime import datetime

load_dotenv()

DB_HOST = os.getenv('FSTR_DB_HOST', 'localhost')

class Database:
    def __init__(self):
        self.conn = sqlite3.connect('mountain_passes.db', check_same_thread=False)
        self.create_tables()

    def create_tables(self):
        with self.conn:
            # Основная таблица для перевалов
            self.conn.execute("""
                CREATE TABLE IF NOT EXISTS pereval_added (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    beauty_title TEXT,
                    title TEXT NOT NULL,
                    other_titles TEXT,
                    connect TEXT,
                    add_time TIMESTAMP,
                    user_email TEXT NOT NULL,
                    user_fam TEXT NOT NULL,
                    user_name TEXT NOT NULL,
                    user_otc TEXT,
                    user_phone TEXT NOT NULL,
                    latitude REAL NOT NULL,
                    longitude REAL NOT NULL,
                    height INTEGER NOT NULL,
                    winter_level TEXT,
                    summer_level TEXT,
                    autumn_level TEXT,
                    spring_level TEXT,
                    status TEXT DEFAULT 'new',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # Таблица для изображений
            self.conn.execute("""
                CREATE TABLE IF NOT EXISTS pereval_images (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    pereval_id INTEGER,
                    image_data TEXT,
                    image_title TEXT,
                    FOREIGN KEY (pereval_id) REFERENCES pereval_added (id)
                )
            """)
            print("✅ Таблицы созданы успешно")

    def add_mountain_pass(self, pass_data: dict) -> dict:
        try:
            with self.conn:
                cursor = self.conn.cursor()

                # Обработка опциональных полей
                other_titles = pass_data.get('other_titles', '')
                connect = pass_data.get('connect', '')

                # Обработка пользователя
                user_otc = pass_data['user'].get('otc', '')

                # Обработка уровней сложности
                level_data = pass_data.get('level', {})
                winter_level = level_data.get('winter', '')
                summer_level = level_data.get('summer', '')
                autumn_level = level_data.get('autumn', '')
                spring_level = level_data.get('spring', '')

                cursor.execute("""
                    INSERT INTO pereval_added (
                        beauty_title, title, other_titles, connect, add_time,
                        user_email, user_fam, user_name, user_otc, user_phone,
                        latitude, longitude, height,
                        winter_level, summer_level, autumn_level, spring_level,
                        status
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    pass_data['beauty_title'],
                    pass_data['title'],
                    other_titles,
                    connect,
                    pass_data['add_time'],
                    pass_data['user']['email'],
                    pass_data['user']['fam'],
                    pass_data['user']['name'],
                    user_otc,
                    pass_data['user']['phone'],
                    float(pass_data['coords']['latitude']),
                    float(pass_data['coords']['longitude']),
                    int(pass_data['coords']['height']),
                    winter_level,
                    summer_level,
                    autumn_level,
                    spring_level,
                    'new'
                ))

                pass_id = cursor.lastrowid

                # Обработка изображений (может быть пустым списком)
                images = pass_data.get('images', [])
                for image in images:
                    cursor.execute("""
                        INSERT INTO pereval_images (pereval_id, image_data, image_title)
                        VALUES (?, ?, ?)
                    """, (pass_id, image['data'], image['title']))

                print(f"✅ Данные добавлены успешно, ID: {pass_id}")
                return {'status': 200, 'message': None, 'id': pass_id}

        except Exception as e:
            print(f"❌ Ошибка при добавлении данных: {e}")
            return {'status': 500, 'message': str(e), 'id': None}