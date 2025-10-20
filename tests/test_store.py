import allure
import jsonschema
import pytest
import requests

from tests.schemas.inventory_schema import INVENTORY_SCHEMA

BASE_URL = "http://5.181.109.28:9090/api/v3"

@allure.feature("Store")
class TestStore:
    @allure.title("Размещение заказа")
    def test_send_store_order(self):
        with allure.step("Отправка запроса на размещение заказа"):
            payload = {
                "id": 1,
                "petId": 1,
                "quantity": 1,
                "status": "placed",
                "complete": True
            }
            responce = requests.post(url=f"{BASE_URL}/store/order", json=payload)

        with allure.step("Проверка статуса ответа и данных о питомце"):
            assert responce.status_code == 200, "Код ответа не совпал с ожидаемым"
            assert responce.json()["id"] == payload["id"]
            assert responce.json()["petId"] == payload["petId"]
            assert responce.json()["quantity"] == payload["quantity"]
            assert responce.json()["status"] == payload["status"]
            assert responce.json()["complete"] == payload["complete"]

    @allure.title("Получение информации о заказе по ID")
    def test_receive_order_info_with_id(self):
        with allure.step("Отправка запрос на получение инфо о заказе"):
            responce = requests.get(url=f"{BASE_URL}/store/order/1")

        with allure.step("Проверка статуса ответа и данных заказа"):
            assert responce.status_code == 200, "Код ответа не совпал с ожидаемым"
            assert responce.json()["id"] == 1, "ID заказа в ответе не совпал с ожидаемым"

    @allure.title("Удаление заказа на ID")
    def test_delete_order_by_id(self):
        with allure.step("Отправка запроса на удаление запроса"):
            responce = requests.delete(url=f"{BASE_URL}/store/order/1")

        with allure.step("Проверка статуса ответа"):
            assert responce.status_code == 200, "Код ответа не совпал с ожидаемым"

        with allure.step("Отправка запроса на получение инфо об удаленном заказе"):
            responce = requests.get(url=f"{BASE_URL}/store/order/1")

        with allure.step("Проверка статуса ответа"):
            assert responce.status_code == 404, "Код ответа не совпал с ожидаемым"

    @allure.title("Попытка получить информацию о несуществующем заказе")
    def test_receive_info_nonexistent_order(self):
        with allure.step("Отправить запрос на получении инфо об несуществующем заказе"):
            responce = requests.get(url=f"{BASE_URL}/store/order/9999")

        with allure.step("Проверка статуса ответа"):
            assert responce.status_code == 404, "Код ответа не совпал с ожидаемым"

    @allure.title("Получение инвентаря магазина")
    def test_receice_inventory_store(self):
        with allure.step("Отправить запрос на получение инвентаря магазина"):
            responce = requests.get(url=f"{BASE_URL}/store/inventory")

        with allure.step("Проверка статуса ответа и валидации JSON-схемы"):
            assert responce.status_code == 200, "Код ответа не совпал с ожидаемым"
            jsonschema.validate(instance=responce.json(), schema=INVENTORY_SCHEMA)