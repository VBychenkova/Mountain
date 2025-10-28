from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from app.models import MountainPass
from app.database import Database
from typing import List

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


# НОВЫЕ МЕТОДЫ ДЛЯ СПРИНТА 2

@app.get("/submitData/{pass_id}", response_model=dict)
async def get_mountain_pass(pass_id: int):
    """
    Получить одну запись (перевал) по её id
    """
    result = db.get_mountain_pass_by_id(pass_id)

    if result:
        return result
    else:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Перевал не найден"
        )


@app.patch("/submitData/{pass_id}")
async def update_mountain_pass(pass_id: int, pass_data: MountainPass):
    """
    Отредактировать существующую запись, если она в статусе new
    """
    result = db.update_mountain_pass(pass_id, pass_data.dict())

    if result['state'] == 1:
        return result
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=result['message']
        )


@app.get("/submitData/", response_model=List[dict])
async def get_user_passes(user_email: str):
    """
    Получить все перевалы пользователя по email
    """
    result = db.get_passes_by_user_email(user_email)
    return result


@app.get("/")
async def root():
    return {"message": "Mountain Pass API is running!"}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000)