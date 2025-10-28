import os
from dotenv import load_dotenv
import sqlite3
from typing import List, Optional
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

        except Exception as e:  # ДОБАВЛЕНО: закрывающий блок except
            print(f"❌ Ошибка при добавлении данных: {e}")
            return {'status': 500, 'message': str(e), 'id': None}


# НОВЫЕ МЕТОДЫ ДЛЯ СПРИНТА 2

    def get_mountain_pass_by_id(self, pass_id: int) -> Optional[dict]:
        """Получить перевал по ID"""
        try:
            with self.conn:
                cursor = self.conn.cursor()

                cursor.execute("""
                       SELECT pa.*, 
                              GROUP_CONCAT(pi.image_title) as image_titles
                       FROM pereval_added pa
                       LEFT JOIN pereval_images pi ON pa.id = pi.pereval_id
                       WHERE pa.id = ?
                       GROUP BY pa.id
                   """, (pass_id,))

                row = cursor.fetchone()
                if row:
                    return {
                        "id": row[0],
                        "beauty_title": row[1],
                        "title": row[2],
                        "other_titles": row[3],
                        "connect": row[4],
                        "add_time": row[5],
                        "user": {
                            "email": row[6],
                            "fam": row[7],
                            "name": row[8],
                            "otc": row[9],
                            "phone": row[10]
                        },
                        "coords": {
                            "latitude": row[11],
                            "longitude": row[12],
                            "height": row[13]
                        },
                        "level": {
                            "winter": row[14],
                            "summer": row[15],
                            "autumn": row[16],
                            "spring": row[17]
                        },
                        "status": row[18],
                        "images": [{"title": title} for title in (row[19].split(',') if row[19] else [])]
                    }
                return None


        except Exception as e:
            print(f"❌ Ошибка при получении перевала: {e}")
            return None


    def update_mountain_pass(self, pass_id: int, pass_data: dict) -> dict:
        """Обновить перевал (только если статус 'new')"""
        try:
            with self.conn:
                cursor = self.conn.cursor()

                # Проверяем статус перевала
                cursor.execute("SELECT status FROM pereval_added WHERE id = ?", (pass_id,))
                result = cursor.fetchone()

                if not result:
                    return {"state": 0, "message": "Перевал не найден"}

                status = result[0]
                if status != 'new':
                    return {"state": 0, "message": f"Редактирование запрещено. Статус: {status}"}

                # Обновляем разрешенные поля
                cursor.execute("""
                        UPDATE pereval_added SET
                            beauty_title = ?, title = ?, other_titles = ?, connect = ?,
                            latitude = ?, longitude = ?, height = ?,
                            winter_level = ?, summer_level = ?, autumn_level = ?, spring_level = ?
                        WHERE id = ?
                    """, (
                    pass_data['beauty_title'],
                    pass_data['title'],
                    pass_data.get('other_titles', ''),
                    pass_data.get('connect', ''),
                    float(pass_data['coords']['latitude']),
                    float(pass_data['coords']['longitude']),
                    int(pass_data['coords']['height']),
                    pass_data['level'].get('winter', ''),
                    pass_data['level'].get('summer', ''),
                    pass_data['level'].get('autumn', ''),
                    pass_data['level'].get('spring', ''),
                    pass_id
                ))

                # Обновляем изображения (удаляем старые, добавляем новые)
                cursor.execute("DELETE FROM pereval_images WHERE pereval_id = ?", (pass_id,))

                for image in pass_data.get('images', []):
                    cursor.execute("""
                            INSERT INTO pereval_images (pereval_id, image_data, image_title)
                            VALUES (?, ?, ?)
                        """, (pass_id, image['data'], image['title']))

                return {"state": 1, "message": "Запись успешно обновлена"}

        except Exception as e:
            print(f"❌ Ошибка при обновлении перевала: {e}")
            return {"state": 0, "message": str(e)}


    def get_passes_by_user_email(self, user_email: str) -> List[dict]:
        """Получить все перевалы пользователя по email"""
        try:
            with self.conn:
                cursor = self.conn.cursor()

                cursor.execute("""
                        SELECT id, title, beauty_title, status, add_time
                        FROM pereval_added 
                        WHERE user_email = ?
                        ORDER BY add_time DESC
                    """, (user_email,))

                passes = []
                for row in cursor.fetchall():
                    passes.append({
                        "id": row[0],
                        "title": row[1],
                        "beauty_title": row[2],
                        "status": row[3],
                        "add_time": row[4]
                    })

                return passes

        except Exception as e:
            print(f"❌ Ошибка при получении перевалов пользователя: {e}")
            return []