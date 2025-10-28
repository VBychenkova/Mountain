from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from app.models import MountainPass
from app.database import Database

app = FastAPI(
    title="Mountain Pass API",
    description="API для добавления данных о горных перевалах",
    version="1.0.0"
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


@app.get("/")
async def root():
    return {"message": "Mountain Pass API is running!"}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)