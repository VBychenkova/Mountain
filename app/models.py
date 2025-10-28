from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime


class User(BaseModel):
    email: str
    fam: str
    name: str
    otc: str = ""  # значение по умолчанию
    phone: str


class Coords(BaseModel):
    latitude: float
    longitude: float
    height: int


class Level(BaseModel):
    winter: str = ""
    summer: str = ""
    autumn: str = ""
    spring: str = ""


class Image(BaseModel):
    data: str
    title: str


class MountainPass(BaseModel):
    beauty_title: str
    title: str
    other_titles: str = ""  # значение по умолчанию
    connect: str = ""  # значение по умолчанию
    add_time: datetime = None  # будет установлено автоматически
    user: User
    coords: Coords
    level: Level = Level()  # объект по умолчанию
    images: List[Image] = []  # пустой список по умолчанию

    # Автоматически устанавливаем время если не указано
    def __init__(self, **data):
        if 'add_time' not in data or data['add_time'] is None:
            data['add_time'] = datetime.now()
        super().__init__(**data)