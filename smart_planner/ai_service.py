# -*- coding: utf-8 -*-
import httpx
import json
import re

OLLAMA_URL = "http://localhost:11434/api/generate"


def advanced_ru_classifier(text: str) -> tuple[str, int]:
    """100% надёжный локальный классификатор по ключевым словам"""
    t = text.lower().strip()

    # 1. РАБОТА
    if any(w in t for w in
           ['отчет', 'отчёт', 'созвон', 'митинг', 'проект', 'кодить', 'програм', 'тест', 'баг', 'клиент', 'задач',
            'начальник', 'коллег', 'офис', 'резюме', 'работа', 'правки', 'дедлайн', 'ворк', 'work', 'бэкенд', 'база']):
        if any(w in t for w in ['большой', 'сложный', 'годовой', 'написать']):
            return "работа", 90
        if any(w in t for w in ['митинг', 'созвон', 'летучка']):
            return "работа", 30
        return "работа", 45

    # 2. ДОМ
    if any(w in t for w in
           ['цвет', 'поли', 'уборка', 'посуд', 'приготовить', 'ед', 'кухн', 'комнат', 'квартир', 'мусор', 'стирк',
            'ремонт', 'пылесос', 'продукт', 'магаз', 'ужин', 'обед', 'завтрак', 'помыть']):
        if 'цвет' in t or 'поли' in t:
            return "дом", 10  # Полить цветы — теперь 10 минут!
        if 'мусор' in t:
            return "дом", 5
        return "дом", 25

    # 3. ОБУЧЕНИЕ
    if any(w in t for w in
           ['лекция', 'курс', 'книг', 'прочитать', 'учить', 'английск', 'язык', 'дз', 'домашк', 'вебинар', 'урок',
            'универ', 'курсач', 'диплом', 'read']):
        if 'диплом' in t or 'курсач' in t:
            return "обучение", 120
        return "обучение", 45

    # 4. ЗДОРОВЬЕ / СПОРТ
    if any(w in t for w in
           ['бассейн', 'плава', 'труд', 'тренир', 'бег', 'зал', 'аптек', 'врач', 'таблет', 'витамин', 'больниц',
            'спорт', 'йога', 'зарядка']):
        if 'таблет' in t or 'витамин' in t:
            return "здоровье", 5
        if any(w in t for w in ['бассейн', 'плава', 'тренир']):
            return "здоровье", 90
        return "здоровье", 45

    # 5. ЛИЧНОЕ
    if any(w in t for w in
           ['фильм', 'кино', 'сериал', 'гулять', 'парк', 'друг', 'встреча', 'кафе', 'ресторан', 'играть', 'плейстейшн',
            'хобби', 'свидание', 'отдых']):
        return "личное", 60

    return "другое", 30


async def analyze_task_smart(description: str) -> tuple[str, int]:
    # Сначала жёстко берём категорию из нашего словаря сверху
    category, base_minutes = advanced_ru_classifier(description)
    final_minutes = base_minutes

    # Пытаемся спросить Ollama только ради микро-подстройки времени
    try:
        prompt = (
            f"У нас есть задача: '{description}'.\n"
            f"Базовое время для неё: {base_minutes} минут.\n"
            f"Верни СТРОГО JSON формат: {{\"final_minutes\": {base_minutes}}}\n"
            f"Если задача очень короткая, уменьши число. Если масштабная — увеличивай."
        )

        payload = {
            "model": "llama3",
            "prompt": prompt,
            "stream": False,
            "options": {"temperature": 0.1}
        }

        async with httpx.AsyncClient(timeout=4.0) as client:
            response = await client.post(OLLAMA_URL, json=payload)
            if response.status_code == 200:
                result = response.json().get("response", "").strip()
                json_match = re.search(r'\{.*?\}', result, re.DOTALL)
                if json_match:
                    data = json.loads(json_match.group(0))
                    ai_minutes = int(data.get("final_minutes", base_minutes))
                    if base_minutes / 3 <= ai_minutes <= base_minutes * 3:
                        final_minutes = ai_minutes
    except Exception:
        # Если Ollama не ответила — неважно, база всё равно применится!
        pass

    return category, final_minutes