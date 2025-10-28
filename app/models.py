from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime


class User(BaseModel):
    email: str
    fam: str
    name: str
    otc: str = ""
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
    other_titles: str = ""
    connect: str = ""
    add_time: datetime = None
    user: User
    coords: Coords
    level: Level = Level()
    images: List[Image] = []

    def __init__(self, **data):
        if 'add_time' not in data or data['add_time'] is None:
            data['add_time'] = datetime.now()
        super().__init__(**data)

class PassResponse(BaseModel):
    id: int
    title: str
    beauty_title: str
    status: str
    add_time: datetime

class UpdateResponse(BaseModel):
    state: int
    message: str