from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
import sqlite3
import json


# Модели данных
class User(BaseModel):
    email: str
    fam: str
    name: str
    otc: str
    phone: str


class Coords(BaseModel):
    latitude: float
    longitude: float
    height: int


class Level(BaseModel):
    winter: Optional[str] = ""
    summer: Optional[str] = ""
    autumn: Optional[str] = ""
    spring: Optional[str] = ""


class Image(BaseModel):
    data: str
    title: str


class MountainPass(BaseModel):
    beauty_title: str
    title: str
    other_titles: str
    connect: str
    add_time: datetime
    user: User
    coords: Coords
    level: Level
    images: List[Image]


# База данных
class Database:
    def __init__(self):
        self.conn = sqlite3.connect('mountain_passes.db', check_same_thread=False)
        self.create_tables()

    def create_tables(self):
        with self.conn:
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

                cursor.execute("""
                    INSERT INTO pereval_added (
                        beauty_title, title, other_titles, connect, add_time,
                        user_email, user_fam, user_name, user_otc, user_phone,
                        latitude, longitude, height,
                        winter_level, summer_level, autumn_level, spring_level
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    pass_data['beauty_title'],
                    pass_data['title'],
                    pass_data['other_titles'],
                    pass_data['connect'],
                    pass_data['add_time'],
                    pass_data['user']['email'],
                    pass_data['user']['fam'],
                    pass_data['user']['name'],
                    pass_data['user']['otc'],
                    pass_data['user']['phone'],
                    float(pass_data['coords']['latitude']),
                    float(pass_data['coords']['longitude']),
                    int(pass_data['coords']['height']),
                    pass_data['level']['winter'],
                    pass_data['level']['summer'],
                    pass_data['level']['autumn'],
                    pass_data['level']['spring']
                ))

                pass_id = cursor.lastrowid

                for image in pass_data['images']:
                    cursor.execute("""
                        INSERT INTO pereval_images (pereval_id, image_data, image_title)
                        VALUES (?, ?, ?)
                    """, (pass_id, image['data'], image['title']))

                print(f"✅ Данные добавлены успешно, ID: {pass_id}")
                return {'status': 200, 'message': None, 'id': pass_id}

        except Exception as e:
            print(f"❌ Ошибка при добавлении данных: {e}")
            return {'status': 500, 'message': str(e), 'id': None}


# FastAPI приложение
app = FastAPI(
    title="Mountain Pass API",
    description="API для добавления данных о горных перевалах",
    version="1.0.0"
)

db = Database()


@app.post("/submitData")
async def submit_data(pass_data: MountainPass):
    """
    Добавление данных о новом перевале
    """
    print("📨 Получен запрос на добавление перевала")
    result = db.add_mountain_pass(pass_data.dict())

    if result['status'] == 200:
        return result
    elif result['status'] == 500:
        raise HTTPException(status_code=500, detail=result['message'])
    else:
        raise HTTPException(status_code=400, detail=result['message'])


@app.get("/")
async def root():
    return {"message": "Mountain Pass API is running!"}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")