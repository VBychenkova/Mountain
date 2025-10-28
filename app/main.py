import logging
import traceback
import sys
import os
from fastapi import FastAPI, HTTPException, status, Query
from fastapi.middleware.cors import CORSMiddleware
from app.models import MountainPass, MountainPassCreate, MountainPassUpdate, MountainPassResponse, UpdateResponse, UserPassesResponse
from app.database import Database
from typing import List

sys.path.append(os.path.dirname(__file__))

# Настройка логирования ДО всех импортов
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

try:
    from models import MountainPassCreate, MountainPassUpdate, MountainPassResponse, UpdateResponse, UserPassesResponse
    from database import Database

    from fastapi import FastAPI, HTTPException, status, Query
    from fastapi.middleware.cors import CORSMiddleware
    from typing import List

    logger.info("✅ All imports successful")

except Exception as e:
    logger.error(f"❌ Import error: {e}")
    logger.error(traceback.format_exc())
    sys.exit(1)


app = FastAPI(
    title="Mountain Pass API",
    description="API для добавления данных о горных перевалах",
    version="2.0.0"
)

# Разрешаем CORS для тестирования
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

try:
    db = Database()
    logger.info("✅ Database initialized successfully")
except Exception as e:
    logger.error(f"❌ Database initialization error: {e}")


@app.post("/submitData", response_model=dict)
async def submit_data(pass_data: MountainPassCreate):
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


@app.get("/submitData/{pass_id}", response_model=MountainPassResponse)
async def get_mountain_pass(pass_id: int):
    """
    Получить одну запись (перевал) по её id
    Выводит всю информацию об объекте, включая статус модерации
    """
    result = db.get_mountain_pass_by_id(pass_id)

    if result:
        return result
    else:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Перевал не найден"
        )


@app.patch("/submitData/{pass_id}", response_model=UpdateResponse)
async def update_mountain_pass(pass_id: int, pass_data: MountainPassUpdate):
    """
    Отредактировать существующую запись, если она в статусе new
    Редактировать можно все поля, кроме ФИО, адреса почты и номера телефона
    """
    result = db.update_mountain_pass(pass_id, pass_data.dict())

    if result['state'] == 1:
        return UpdateResponse(**result)
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=result['message']
        )


@app.get("/submitData/", response_model=UserPassesResponse)
async def get_user_passes(user__email: str = Query(..., alias="user__email")):
    """
    Список данных обо всех объектах, которые пользователь с почтой отправил на сервер
    """
    result = db.get_passes_by_user_email(user__email)
    return UserPassesResponse(passes=result)


@app.get("/")
async def root():
    return {"message": "Mountain Pass API is running!"}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000)