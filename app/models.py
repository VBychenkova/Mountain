from pydantic import BaseModel, Field, validator
from typing import List, Optional
from datetime import datetime
from enum import Enum


class User(BaseModel):
    email: str = Field(..., description="Email пользователя")
    fam: str = Field(..., description="Фамилия")
    name: str = Field(..., description="Имя")
    otc: str = Field("", description="Отчество")
    phone: str = Field(..., description="Телефон")

    @validator('email')
    def validate_email(cls, v):
        if '@' not in v:
            raise ValueError('Email должен содержать @')
        return v


class Coords(BaseModel):
    latitude: float = Field(..., ge=-90, le=90, description="Широта")
    longitude: float = Field(..., ge=-180, le=180, description="Долгота")
    height: int = Field(..., ge=0, description="Высота")


class Level(BaseModel):
    winter: str = Field("", description="Сложность зимой")
    summer: str = Field("", description="Сложность летом")
    autumn: str = Field("", description="Сложность осенью")
    spring: str = Field("", description="Сложность весной")


class Image(BaseModel):
    data: str = Field(..., description="Base64 encoded image data")
    title: str = Field(..., description="Название изображения")


class PassStatus(str, Enum):
    NEW = "new"
    PENDING = "pending"
    ACCEPTED = "accepted"
    REJECTED = "rejected"


class MountainPass(BaseModel):
    beauty_title: str = Field(..., description="Краткое название")
    title: str = Field(..., description="Название")
    other_titles: str = Field("", description="Другие названия")
    connect: str = Field("", description="Соединение")
    add_time: datetime = Field(default_factory=datetime.now, description="Время добавления")
    user: User = Field(..., description="Пользователь")
    coords: Coords = Field(..., description="Координаты")
    level: Level = Field(default_factory=Level, description="Уровни сложности")
    images: List[Image] = Field(default_factory=list, description="Изображения")

    class Config:
        use_enum_values = True


class MountainPassCreate(MountainPass):
    """Модель для создания перевала"""
    pass


class MountainPassUpdate(BaseModel):
    """Модель для обновления перевала - только разрешенные поля"""
    beauty_title: Optional[str] = None
    title: Optional[str] = None
    other_titles: Optional[str] = None
    connect: Optional[str] = None
    coords: Optional[Coords] = None
    level: Optional[Level] = None
    images: Optional[List[Image]] = None

    @validator('*', pre=True)
    def check_not_empty(cls, v, field):
        if v == "":
            raise ValueError(f'{field.name} не может быть пустой строкой')
        return v


class MountainPassResponse(MountainPass):
    """Модель ответа с ID перевала"""
    id: int = Field(..., description="ID перевала")
    status: PassStatus = Field(..., description="Статус модерации")

    class Config:
        orm_mode = True


class PassListResponse(BaseModel):
    """Модель для списка перевалов пользователя"""
    id: int = Field(..., description="ID перевала")
    title: str = Field(..., description="Название")
    beauty_title: str = Field(..., description="Краткое название")
    status: str = Field(..., description="Статус")
    add_time: datetime = Field(..., description="Время добавления")


class UpdateResponse(BaseModel):
    """Модель ответа для PATCH запроса"""
    state: int = Field(..., description="1 - успешно, 0 - ошибка")
    message: str = Field(..., description="Сообщение")


class UserPassesResponse(BaseModel):
    """Модель ответа для списка перевалов пользователя"""
    passes: List[PassListResponse] = Field(..., description="Список перевалов")


class ErrorResponse(BaseModel):
    detail: str = Field(..., description="Описание ошибки")