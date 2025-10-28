import requests
import json
import time
import sys
import os


def test_production_api():
    """Тесты для работающего API на Render.com"""
    print("🌐 Запуск тестов Production API...")

    BASE_URL = "https://mountain-icj5.onrender.com"

    # Тестовые данные
    sample_data = {
        "beauty_title": "Production Тестовый перевал",
        "title": "Production Тест горного перевала",
        "other_titles": "Production Тест",
        "connect": "Production соединение долин",
        "add_time": "2024-01-25T12:00:00",
        "user": {
            "email": f"production_test_{int(time.time())}@example.com",  # Уникальный email
            "fam": "ProductionТестов",
            "name": "ProductionИван",
            "otc": "ProductionПетрович",
            "phone": "+79997776655"
        },
        "coords": {
            "latitude": 54.555555,
            "longitude": 45.666666,
            "height": 2900
        },
        "level": {
            "winter": "2A",
            "summer": "2B",
            "autumn": "1A",
            "spring": "1B"
        },
        "images": [
            {
                "data": "data:image/jpeg;base64,production_test_data_12345",
                "title": "Production Тестовое фото"
            }
        ]
    }

    try:
        # Тест 1: Проверка доступности API
        print("🔗 Тест доступности API...")
        response = requests.get(f"{BASE_URL}/")
        assert response.status_code == 200, f"API недоступен. Status: {response.status_code}"
        assert response.json()["message"] == "Mountain Pass API is running!"
        print("✅ API доступен")

        # Тест 2: Health check
        print("❤️ Тест health check...")
        response = requests.get(f"{BASE_URL}/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"
        print("✅ Health check работает")

        # Тест 3: Добавление перевала
        print("📨 Тест добавления перевала...")
        response = requests.post(
            f"{BASE_URL}/submitData",
            json=sample_data,
            headers={"Content-Type": "application/json"}
        )
        assert response.status_code == 200, f"Ошибка добавления: {response.text}"
        add_result = response.json()
        assert add_result['status'] == 200
        assert add_result['id'] is not None
        pass_id = add_result['id']
        print(f"✅ Перевал добавлен, ID: {pass_id}")

        # Небольшая пауза для обработки данных
        time.sleep(2)

        # Тест 4: Получение добавленного перевала
        print("🔍 Тест получения перевала...")
        response = requests.get(f"{BASE_URL}/submitData/{pass_id}")
        assert response.status_code == 200, f"Ошибка получения: {response.text}"
        pass_data = response.json()

        # Проверяем корректность данных
        assert pass_data['id'] == pass_id
        assert pass_data['title'] == sample_data['title']
        assert pass_data['beauty_title'] == sample_data['beauty_title']
        assert pass_data['user']['email'] == sample_data['user']['email']
        assert pass_data['coords']['latitude'] == sample_data['coords']['latitude']
        assert pass_data['status'] == 'new'
        print("✅ Перевал успешно получен и данные корректны")

        # Тест 5: Обновление перевала
        print("✏️ Тест обновления перевала...")
        update_data = {
            "title": "Обновленное через Production API название",
            "level": {
                "winter": "3A",
                "summer": "3B"
            }
        }

        response = requests.patch(
            f"{BASE_URL}/submitData/{pass_id}",
            json=update_data,
            headers={"Content-Type": "application/json"}
        )
        assert response.status_code == 200, f"Ошибка обновления: {response.text}"
        update_result = response.json()
        assert update_result['state'] == 1
        print("✅ Перевал успешно обновлен")

        # Тест 6: Получение перевалов пользователя
        print("👥 Тест перевалов пользователя...")
        user_email = sample_data['user']['email']
        response = requests.get(
            f"{BASE_URL}/submitData/",
            params={"user__email": user_email}
        )
        assert response.status_code == 200, f"Ошибка получения перевалов пользователя: {response.text}"
        user_passes = response.json()
        assert 'passes' in user_passes
        assert len(user_passes['passes']) >= 1
        print(f"✅ Найдено {len(user_passes['passes'])} перевалов пользователя")

        # Тест 7: Получение несуществующего перевала
        print("❌ Тест несуществующего перевала...")
        response = requests.get(f"{BASE_URL}/submitData/999999")
        assert response.status_code == 404, "Должна быть ошибка 404 для несуществующего перевала"
        print("✅ Несуществующий перевал корректно обработан")

        print("🎉 Все Production тесты пройдены успешно!")
        return True

    except requests.exceptions.ConnectionError:
        print("❌ Не удалось подключиться к API. Проверьте URL и доступность сервера.")
        return False
    except requests.exceptions.Timeout:
        print("❌ Таймаут подключения к API.")
        return False
    except Exception as e:
        print(f"❌ Ошибка в тестах: {e}")
        return False


def test_api_with_invalid_data():
    """Тест отправки некорректных данных"""
    print("\n🧪 Тест некорректных данных...")

    BASE_URL = "https://mountain-icj5.onrender.com"

    invalid_data = {
        "title": "Неполные данные",
        "user": {
            "email": "invalid-email",  # Невалидный email
            "fam": "Test",
            "name": "Test",
            "phone": "123"
        },
        "coords": {
            "latitude": 1000,  # Невалидная широта
            "longitude": 2000,  # Невалидная долгота
            "height": -100  # Невалидная высота
        }
    }

    try:
        response = requests.post(
            f"{BASE_URL}/submitData",
            json=invalid_data,
            headers={"Content-Type": "application/json"}
        )
        # FastAPI должен вернуть 422 за невалидные данные
        assert response.status_code == 422, f"Ожидалась ошибка 422, получен: {response.status_code}"
        print("✅ Некорректные данные правильно отклонены")
        return True
    except Exception as e:
        print(f"❌ Ошибка теста некорректных данных: {e}")
        return False


if __name__ == "__main__":
    print("🚀 Запуск Production тестов с requests...")

    success1 = test_production_api()
    success2 = test_api_with_invalid_data()

    if success1 and success2:
        print("\n🎉 Все Production тесты успешно пройдены!")
    else:
        print("\n💥 Некоторые тесты не пройдены")
        exit(1)