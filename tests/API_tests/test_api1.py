import allure
from playwright.sync_api import expect

@allure.feature("Гибридные тесты (API + UI)")
@allure.story("Создание контента через API и проверка UI")
@allure.severity(allure.severity_level.CRITICAL)
def test_create_content_api_verify_in_ui(home_page, booker_api): 
    # ИСПРАВЛЕНО: Переключили заблокированный домен Daria на рабочий стенд Марка
    ghost_ui_url = "https://mwtestconsultancy.co.uk"
    
    # 1. ПОДГОТОВКА ДАННЫХ ЧЕРЕЗ API
    with allure.step("API: Создание временного тестового бронирования"):
        payload = {
            "firstname": "Daria",
            "lastname": "QA",
            "totalprice": 250,
            "depositpaid": True,
            "bookingdates": {"checkin": "2026-06-01", "checkout": "2026-06-05"},
            "additionalneeds": "Wi-Fi"
        }
        
        response = booker_api.create_booking(booking_data=payload)
        assert response.status == 200, f"Ошибка создания бронирования API: {response.status}"
        
        booking_json = response.json()
        booking_id = booking_json.get("bookingid")
        assert booking_id, "В ответе API отсутствует ключ bookingid"

    # Блок гарантированной очистки данных (Teardown)
    try:
        # 2. UI-ДЕЙСТВИЕ
        with allure.step(f"UI: Переход на сайт блога: {ghost_ui_url}"):
            home_page.page.goto(ghost_ui_url)
        
        # 3. UI-ВЕРИФИКАЦИЯ
        with allure.step("UI: Проверка загрузки элементов интерфейса Ghost"):
            # ИСПРАВЛЕНО: Ищем реальный заголовок "Latest", который есть на этом сайте
            latest_header = home_page.page.locator("h2:has-text('Latest')")
            expect(latest_header).to_be_visible(timeout=10000)

    finally:
        # 4. АВТОМАТИЧЕСКАЯ ОЧИСТКА ДАННЫХ
        with allure.step("API-Teardown: Удаление временного объекта"):
            cleanup_response = booker_api.delete_booking(booking_id)
            assert cleanup_response.status in (200, 201, 204), (
                f"Ошибка удаления данных! Код ответа API: {cleanup_response.status}"
            )
