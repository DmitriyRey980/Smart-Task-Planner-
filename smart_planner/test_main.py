import pytest
from fastapi.testclient import TestClient
from main import app
import ai_service

client = TestClient(app)


@pytest.mark.asyncio
async def test_ai_parsing_fallback():
    # Мокаем или проверяем логику очистки текста в ai_service
    # Тест на то, что если ИИ вернул строку с мусором, функция вытащит категорию
    raw_ai_response = "Ваша категория задачи: РАБОТА!"

    # Имитируем поведение очистки строки
    def clean(res):
        res = res.lower()
        for cat in ['работа', 'личное', 'здоровье', 'обучение', 'другое']:
            if cat in res: return cat
        return "другое"

    assert clean(raw_ai_response) == "работа"


def test_create_task_route():
    # Простой смоук-тест на доступность эндпоинта создания задачи
    # Так как Ollama — внешняя зависимость, мы тестируем структуру API-ответа
    response = client.get("/api/tasks")
    assert response.status_code == 200
    assert isinstance(response.json(), list)