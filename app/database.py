import sys
import os
from dotenv import load_dotenv
import sqlite3
from typing import List, Optional
from datetime import datetime

#sys.path.append(os.path.dirname(__file__))

load_dotenv()

DB_HOST = os.getenv('FSTR_DB_HOST', 'localhost')

class Database:
    def __init__(self):
        # Получаем параметры из переменных окружения
        self.db_host = os.getenv('FSTR_DB_HOST', 'localhost')
        self.db_port = os.getenv('FSTR_DB_PORT', '5432')  # для PostgreSQL
        self.db_login = os.getenv('FSTR_DB_LOGIN')
        self.db_password = os.getenv('FSTR_DB_PASS')
        self.db_name = os.getenv('FSTR_DB_NAME', 'mountain_passes.db')

        print(f"🔧 Параметры БД:")
        print(f"   Host: {self.db_host}")
        print(f"   Port: {self.db_port}")
        print(f"   Login: {self.db_login}")
        print(f"   Password: {'*' * len(self.db_password) if self.db_password else 'None'}")
        print(f"   DB Name: {self.db_name}")

        # Проверяем, что обязательные переменные установлены
        if not all([self.db_host, self.db_port, self.db_login, self.db_password]):
            print("⚠️  Предупреждение: не все переменные окружения установлены")
            print("   Используется SQLite по умолчанию")

        # Пока используем SQLite, но логируем параметры
        self.conn = sqlite3.connect(self.db_name, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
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


    def get_mountain_pass_by_id(self, pass_id: int) -> Optional[dict]:
        """Получить перевал по ID со всей информацией и статусом"""
        try:
            with self.conn:
                cursor = self.conn.cursor()

                # Получаем основную информацию о перевале
                cursor.execute("""
                    SELECT * FROM pereval_added WHERE id = ?
                """, (pass_id,))

                row = cursor.fetchone()
                if not row:
                    return None

                # Получаем изображения
                cursor.execute("""
                    SELECT image_data, image_title FROM pereval_images 
                    WHERE pereval_id = ?
                """, (pass_id,))

                images = []
                for img_row in cursor.fetchall():
                    images.append({
                        "data": img_row['image_data'],
                        "title": img_row['image_title']
                    })

                # Формируем полный ответ
                return {
                    "id": row['id'],
                    "beauty_title": row['beauty_title'],
                    "title": row['title'],
                    "other_titles": row['other_titles'],
                    "connect": row['connect'],
                    "add_time": row['add_time'],
                    "user": {
                        "email": row['user_email'],
                        "fam": row['user_fam'],
                        "name": row['user_name'],
                        "otc": row['user_otc'],
                        "phone": row['user_phone']
                    },
                    "coords": {
                        "latitude": row['latitude'],
                        "longitude": row['longitude'],
                        "height": row['height']
                    },
                    "level": {
                        "winter": row['winter_level'],
                        "summer": row['summer_level'],
                        "autumn": row['autumn_level'],
                        "spring": row['spring_level']
                    },
                    "images": images,
                    "status": row['status']
                }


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

                status = result['status']
                if status != 'new':
                    return {"state": 0, "message": f"Редактирование запрещено. Статус: {status}"}

                # Обновляем только разрешенные поля (без данных пользователя)
                update_fields = []
                update_values = []

                if 'beauty_title' in pass_data and pass_data['beauty_title'] is not None:
                    update_fields.append("beauty_title = ?")
                    update_values.append(pass_data['beauty_title'])

                if 'title' in pass_data and pass_data['title'] is not None:
                    update_fields.append("title = ?")
                    update_values.append(pass_data['title'])

                if 'other_titles' in pass_data and pass_data['other_titles'] is not None:
                    update_fields.append("other_titles = ?")
                    update_values.append(pass_data['other_titles'])

                if 'connect' in pass_data and pass_data['connect'] is not None:
                    update_fields.append("connect = ?")
                    update_values.append(pass_data['connect'])

                # Обновляем координаты если есть
                if 'coords' in pass_data and pass_data['coords'] is not None:
                    update_fields.extend(["latitude = ?", "longitude = ?", "height = ?"])
                    update_values.extend([
                        float(pass_data['coords']['latitude']),
                        float(pass_data['coords']['longitude']),
                        int(pass_data['coords']['height'])
                    ])

                # Обновляем уровни сложности если есть
                if 'level' in pass_data and pass_data['level'] is not None:
                    level = pass_data['level']
                    update_fields.extend([
                        "winter_level = ?", "summer_level = ?",
                        "autumn_level = ?", "spring_level = ?"
                    ])
                    update_values.extend([
                        level.get('winter', ''),
                        level.get('summer', ''),
                        level.get('autumn', ''),
                        level.get('spring', '')
                    ])

                if update_fields:
                    update_values.append(pass_id)
                    query = f"UPDATE pereval_added SET {', '.join(update_fields)} WHERE id = ?"
                    cursor.execute(query, update_values)

                    # Обновляем изображения если есть
                if 'images' in pass_data and pass_data['images'] is not None:
                    cursor.execute("DELETE FROM pereval_images WHERE pereval_id = ?", (pass_id,))
                    for image in pass_data['images']:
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