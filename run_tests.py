import sys
import os


def run_all_tests():
    print("🚀 Запуск всех тестов...")

    try:
        # Основные тесты API
        print("\n" + "=" * 60)
        print("🌐 ОСНОВНЫЕ ТЕСТЫ API")
        print("=" * 60)
        from tests.test_api import test_production_api, test_api_with_invalid_data
        test_production_api()
        test_api_with_invalid_data()
        print("✅ Основные тесты пройдены")

        # Расширенные тесты
        print("\n" + "=" * 60)
        print("🚀 РАСШИРЕННЫЕ ТЕСТЫ")
        print("=" * 60)
        from tests.test_api_extended import test_complete_workflow, test_error_scenarios, test_data_validation
        test_complete_workflow()
        test_error_scenarios()
        test_data_validation()
        print("✅ Расширенные тесты пройдены")

        return True

    except Exception as e:
        print(f"❌ Ошибка: {e}")
        return False


if __name__ == "__main__":
    success = run_all_tests()

    if success:
        print("\n🎉 Все тесты успешно пройдены!")
    else:
        print("\n💥 Тесты не пройдены")

    sys.exit(0 if success else 1)