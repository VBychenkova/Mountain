import requests
import time
import pytest

BASE_URL = "https://mountain-icj5.onrender.com"


def test_complete_workflow():
    """Полный тестовый сценарий работы пользователя"""
    print("🎯 Тест полного workflow...")

    # Уникальные данные для теста
    timestamp = int(time.time())
    user_email = f"workflow_test_{timestamp}@example.com"

    # 1. Добавляем первый перевал
    pass1_data = {
        "beauty_title": "Workflow Перевал 1",
        "title": "Тестовый перевал workflow",
        "user": {
            "email": user_email,
            "fam": "WorkflowФамилия",
            "name": "WorkflowИмя",
            "phone": "+79991112233"
        },
        "coords": {
            "latitude": 55.111111,
            "longitude": 46.222222,
            "height": 2700
        },
        "level": {
            "winter": "1A",
            "summer": "1B"
        },
        "images": []
    }

    response = requests.post(f"{BASE_URL}/submitData", json=pass1_data)
    assert response.status_code == 200
    pass1_id = response.json()['id']
    print(f"✅ Перевал 1 добавлен, ID: {pass1_id}")

    # 2. Добавляем второй перевал тому же пользователю
    pass2_data = pass1_data.copy()
    pass2_data["title"] = "Второй workflow перевал"
    pass2_data["coords"]["latitude"] = 55.333333

    response = requests.post(f"{BASE_URL}/submitData", json=pass2_data)
    assert response.status_code == 200
    pass2_id = response.json()['id']
    print(f"✅ Перевал 2 добавлен, ID: {pass2_id}")

    # 3. Проверяем что у пользователя 2 перевала
    response = requests.get(f"{BASE_URL}/submitData/", params={"user__email": user_email})
    assert response.status_code == 200
    user_passes = response.json()['passes']
    assert len(user_passes) == 2
    print(f"✅ У пользователя {len(user_passes)} перевала")

    # 4. Обновляем первый перевал
    update_data = {
        "title": "Обновленный workflow перевал",
        "level": {
            "winter": "2A"
        }
    }

    response = requests.patch(f"{BASE_URL}/submitData/{pass1_id}", json=update_data)
    assert response.status_code == 200
    print("✅ Перевал 1 обновлен")

    # 5. Проверяем что обновление применилось
    response = requests.get(f"{BASE_URL}/submitData/{pass1_id}")
    assert response.status_code == 200
    updated_pass = response.json()
    assert updated_pass['title'] == update_data['title']
    assert updated_pass['level']['winter'] == update_data['level']['winter']
    print("✅ Обновления корректно применились")

    print("🎉 Полный workflow тест пройден!")


def test_error_scenarios():
    """Тест различных сценариев ошибок"""
    print("🚨 Тест сценариев ошибок...")

    # 1. Попытка обновления несуществующего перевала
    response = requests.patch(
        f"{BASE_URL}/submitData/999999",
        json={"title": "test"}
    )
    assert response.status_code in [404, 400]  # Может быть 404 или 400
    print("✅ Несуществующий перевал не обновляется")

    # 2. Отсутствие обязательных полей
    incomplete_data = {
        "title": "Только название",
        # Нет user, coords и других обязательных полей
    }

    response = requests.post(f"{BASE_URL}/submitData", json=incomplete_data)
    assert response.status_code == 422  # Validation error
    print("✅ Неполные данные правильно отклоняются")

    # 3. Неверный email в параметрах
    response = requests.get(f"{BASE_URL}/submitData/", params={"user__email": "not-an-email"})
    # Может быть 200 с пустым списком или 422
    assert response.status_code in [200, 422]
    print("✅ Неверный email параметр обработан")

    print("🎉 Тесты ошибок пройдены!")


def test_data_validation():
    """Тест валидации данных"""
    print("🔍 Тест валидации данных...")

    test_cases = [
        {
            "name": "Неверная широта",
            "data": {
                "title": "Test",
                "user": {"email": "test@test.com", "fam": "Test", "name": "Test", "phone": "123"},
                "coords": {"latitude": 1000, "longitude": 50, "height": 1000}  # Широта > 90
            }
        },
        {
            "name": "Отрицательная высота",
            "data": {
                "title": "Test",
                "user": {"email": "test@test.com", "fam": "Test", "name": "Test", "phone": "123"},
                "coords": {"latitude": 50, "longitude": 50, "height": -100}  # Высота < 0
            }
        },
        {
            "name": "Неверный email",
            "data": {
                "title": "Test",
                "user": {"email": "not-an-email", "fam": "Test", "name": "Test", "phone": "123"},
                "coords": {"latitude": 50, "longitude": 50, "height": 1000}
            }
        }
    ]

    for test_case in test_cases:
        response = requests.post(f"{BASE_URL}/submitData", json=test_case["data"])
        assert response.status_code == 422, f"Тест '{test_case['name']}' не прошел валидацию"
        print(f"✅ {test_case['name']} - валидация работает")

    print("🎉 Все тесты валидации пройдены!")


if __name__ == "__main__":
    print("🚀 Запуск расширенных тестов API...")

    try:
        test_complete_workflow()
        print("\n" + "=" * 50)
        test_error_scenarios()
        print("\n" + "=" * 50)
        test_data_validation()

        print("\n🎉 Все расширенные тесты успешно пройдены!")
    except Exception as e:
        print(f"\n💥 Ошибка в тестах: {e}")
        exit(1)