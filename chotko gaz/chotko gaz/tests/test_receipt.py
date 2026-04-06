import pytest
import allure
from receipt_generator import ReceiptGenerator

@allure.feature("Кассовый модуль")
class TestReceipt:

    @allure.story("Расчёт стоимости")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.parametrize("items, discount, expected_total", [
        ([{"name": "Бассейн", "quantity": 2, "price": 500}], 10, 1080.0), # (1000 - 100) + 20%
        ([{"name": "Тренажер", "quantity": 1, "price": 1000}], 0, 1200.0), # 1000 + 20%
    ])
    def test_calculation_logic(self, items, discount, expected_total):
        with allure.step("Инициализация генератора и расчет"):
            rg = ReceiptGenerator(items, discount_pct=discount)
            result = rg.calculate_totals()
        
        with allure.step(f"Проверка итоговой суммы: ожидаем {expected_total}"):
            assert result["total"] == expected_total

    @allure.story("Валидация")
    @pytest.mark.parametrize("items, discount, error_msg", [
        ([], 0, "Корзина пуста"),
        ([{"name": "Х", "quantity": 1, "price": -100}], 0, "Некорректная цена"),
        ([{"name": "Х", "quantity": 1, "price": 100}], 51, "Скидка не может быть более 50%"),
    ])
    def test_validation_errors(self, items, discount, error_msg):
        with allure.step("Проверка выброса исключения при некорректных данных"):
            with pytest.raises(ValueError) as excinfo:
                ReceiptGenerator(items, discount_pct=discount)
            assert error_msg in str(excinfo.value)

    @allure.story("Генерация чека")
    def test_payment_methods(self):
        items = [{"name": "Групповое занятие", "quantity": 1, "price": 800}]
        
        with allure.step("Создание чека с безналичным расчетом"):
            rg = ReceiptGenerator(items, payment_method="Безналичный расчет")
            receipt = rg.generate_text_receipt()
            assert "Способ оплаты: Безналичный расчет" in receipt
            allure.attach(receipt, name="Текстовый чек", attachment_type=allure.attachment_type.TEXT)

    @allure.story("Граничные случаи")
    def test_edge_cases(self):
        with allure.step("Длинное название услуги"):
            items = [{"name": "Очень длинное название услуги которое должно обрезаться", "quantity": 1, "price": 100}]
            rg = ReceiptGenerator(items)
            receipt = rg.generate_text_receipt()
            assert "Очень длинное назван" in receipt # Проверка обрезки в 20 символов
        
        with allure.step("0% налог"):
            rg = ReceiptGenerator([{"name": "Услуга", "quantity": 1, "price": 100}], tax_pct=0)
            assert rg.calculate_totals()["tax"] == 0
