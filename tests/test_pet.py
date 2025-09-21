import allure
import jsonschema
import pytest
import requests

from tests.schemas import pet_schema
from tests.schemas.pet_schema import PET_SCHEMA

BASE_URL = "http://5.181.109.28:9090/api/v3"

@allure.feature("Pet")
class TestPet:
    @allure.title("Попытка удалить несуществующего питомца")
    def test_delete_nonexistent_pet(self):
        with allure.step("Отправка запроса на удаление несуществующего питомца"):
            responce = requests.delete(url=f"{BASE_URL}/pet/9999")

        with allure.step("Проверка статуса ответа"):
            assert responce.status_code == 200, "Код ответа не совпал с ожидаемым"

        with allure.step("Проверка текстового ответа"):
            assert responce.text == "Pet deleted", "Текст ответа не совпал с ожидаемым"

    @allure.title("Попытка обновить несуществующего питомца")
    def test_update_nonexistent_pet(self):
        with allure.step("Отправка запроса на обновление несуществующего питомца"):
            payload = {
                "id": 9999,
                "name": "Non-existent Pet",
                "status": "available"
            }
            responce = requests.put(url=f"{BASE_URL}/pet", json=payload)

        with allure.step("Проверка статуса ответа"):
            assert responce.status_code == 404, "Код ответа не совпал с ожидаемым"

        with allure.step("Проверка текстового ответа"):
            assert responce.text == "Pet not found", "Текст ответа не совпал с ожидаемым"

    @allure.title("Попытка получить информацию о несуществующем питомце")
    def test_find_nonexistent_pet(self):
        with allure.step("Отправка запроса на получение несуществующего питомца"):
            responce = requests.get(url=f"{BASE_URL}/pet/9999")

        with allure.step("Проверка статуса ответа"):
            assert responce.status_code == 404, "Код ответа не совпал с ожидаемым"

        with allure.step("Проверка текстового ответа"):
            assert responce.text == "Pet not found", "Текст ответа не совпал с ожидаемым"

    @allure.title("Добавление нового питомца")
    def test_add_pet(self):
        with allure.step("Отправка запроса на добавление нового питомца"):
            payload = {
                "id": 10,
                "name": "doggie",
                "category": {
                    "id": 1,
                    "name": "Dogs"
                },
                "photoUrls": ["string"],
                "tags": [{"id": 0, "name": "string"}],
                "status": "available"
            }
            responce = requests.post(url=f"{BASE_URL}/pet", json=payload)
            responce_json = responce.json()

        with allure.step("Проверка статуса ответа и валидации JSON-схемы"):
            assert responce.status_code == 200, "Код ответа не совпал с ожидаемым"
            jsonschema.validate(instance=responce.json(), schema=PET_SCHEMA)

        with allure.step("Проверка параметров питомца в ответе"):
            assert responce_json["id"] == payload["id"], "id питомца не совпадает с ожидаемым"
            assert responce_json["name"] == payload["name"], "name питомца не совпадает с ожидаемым"
            assert responce_json["category"] == payload["category"], "category питомца не совпадает с ожидаемым"
            assert responce_json["photoUrls"] == payload["photoUrls"], "photoUrls питомца не совпадает с ожидаемым"
            assert responce_json["tags"] == payload["tags"], "tags питомца не совпадает с ожидаемым"
            assert responce_json["status"] == payload["status"], "status питомца не совпадает с ожидаемым"

    @allure.title("Получение инфо о питомце по ID")
    def test_get_pet_by_id(self, create_pet):
        with allure.step("Получение ID созданного питомца"):
            pet_id = create_pet["id"]

        with allure.step("Отправка запроса на получение инфо о питомце по ID"):
            responce = requests.get(url=f"{BASE_URL}/pet/{pet_id}")

        with allure.step("Проверка статуса ответа и данных питомца"):
            assert responce.status_code == 200, "Код ответа не совпал с ожидаемым"
            assert responce.json()["id"] == pet_id, "id питомца не совпадает с ожидаемым"

    @allure.title("Обновление инфо о питомце")
    def test_update_pet_by_id(self, create_pet):
        with allure.step("Получение ID созданного питомца"):
            pet_id = create_pet["id"]

        with allure.step("Отправка запроса на обновление данных о питомце"):
            payload = {
                "id": pet_id,
                "name": "doggie Updated",
                "status": "sold"
            }
            responce = requests.put(url=f"{BASE_URL}/pet", json=payload)

        with allure.step("Проверка статуса ответа и данных о питомце"):
            assert responce.status_code == 200, "Код ответа не совпал с ожидаемым"
            assert responce.json()["id"] == payload["id"]
            assert responce.json()["name"] == payload["name"]
            assert responce.json()["status"] == payload["status"]

    @allure.title("Удаление питомца по ID")
    def test_delete_pet_by_id(self, create_pet):
        with allure.step("Получение ID созданного питомца"):
            pet_id = create_pet["id"]

        with allure.step("Отправка запроса на удаление данных о питомце"):
            responce = requests.delete(url=f"{BASE_URL}/pet/{pet_id}")

        with allure.step("Проверка статуса ответа"):
            assert responce.status_code == 200, "Код ответа не совпал с ожидаемым"

        with allure.step("Отправка запроса на получение данных об удаленном питомце"):
            responce = requests.get(url=f"{BASE_URL}/pet/{pet_id}")

        with allure.step("Проверка статуса ответа"):
            assert responce.status_code == 404, "Код ответа не совпал с ожидаемым"

    @allure.title("Получение списка питомцев по статусу")
    @pytest.mark.parametrize(
        "status, expected_status_code",
        [
            ("available", 200),
            ("pending", 200),
            ("sold", 200)
        ]
    )
    def test_get_pets_by_status(self, status, expected_status_code):
        with allure.step(f"Отправка запроса на получение списка питомцев по статусу {status}"):
            responce = requests.get(f"{BASE_URL}/pet/findByStatus", params={"status": status})

        with allure.step("Проверка статуса ответа и формата данных"):
            assert responce.status_code == expected_status_code, "Код ответа не совпал с ожидаемым"
            assert isinstance(responce.json(), list)

    def test_get_pets_by_empty_status(self):
        with allure.step("Отправка запроса на получение списка питомцев по пустому статусу"):
            responce = requests.get(f"{BASE_URL}/pet/findByStatus", params={"status": ""})

        with allure.step("Проверка статуса ответа и формата данных"):
            assert responce.status_code == 400, "Код ответа не совпал с ожидаемым"
            assert isinstance(responce.json(), object)