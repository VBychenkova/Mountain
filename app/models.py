from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class User(BaseModel):
    email: str  # было: EmailStr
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