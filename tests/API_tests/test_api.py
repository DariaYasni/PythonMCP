import random
import allure
import pytest
import requests
from pages.home_page import HomePage


@pytest.fixture(scope="function")
def home_page(page):
    return HomePage(page)


@allure.feature("Гибридные тесты Ghost (Часть 1)")
def test_verify_published_article_api_and_ui(home_page, ghost_url, ghost_admin_token):
    # ИСПРАВЛЕНО: Добавлено ключевое слово 'if' и автоматическое переключение путей для облака
    if "ghost.io" in ghost_url:
        ghost_api_url = f"{ghost_url.rstrip('/')}/api/v5/admin/posts/"
    else:
        ghost_api_url = f"{ghost_url.rstrip('/')}/ghost/api/v5/admin/posts/"
        
    headers = {
        "Authorization": f"Ghost {ghost_admin_token}",
        "Content-Type": "application/json",
        "User-Agent": "Mozilla/5.0"
    }
    
    with allure.step("API: Проверка связи с новым стендом"):
        # ИСПРАВЛЕНО: Добавлен таймаут 15 секунд для стабильности сетевого запроса
        response = requests.get(ghost_api_url, headers=headers, timeout=15)
        assert response.status_code == 200
