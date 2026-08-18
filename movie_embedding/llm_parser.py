import json
import httpx
from config import settings

class MovieParser:
    def __init__(self):
        self.api_url = settings.LLAMA_API_URL
        self.api_key = settings.API_KEY
        self.model = settings.MODEL_NAME
    
    def parse(self, raw_text: str) -> dict:
        prompt = f"""
Ты — ассистент по извлечению информации о фильмах.

Проанализируй следующий текст из MD-файла и извлеки из него данные о фильме.

Текст:
{raw_text[:8000]}

Верни ТОЛЬКО JSON в следующем формате:
{{
    "title": "название фильма",
    "description": "краткое описание сюжета (2-3 предложения)",
    "year": "год выпуска (если есть)",
    "genre": "жанр (если есть)"
}}

Если какое-то поле не найдено, оставь его пустым.
Ответ должен быть только JSON, без пояснений.
"""
        
        messages = [
            {"role": "system", "content": "Ты — точный и внимательный ассистент. Отвечаешь только JSON."},
            {"role": "user", "content": prompt}
        ]
        
        payload = {
            "model": "llama",
            "messages": messages,
            "temperature": 0.1,
            "top_p": 0.9,
            "stream": False
        }
        
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
        
        try:
            with httpx.Client(timeout=120.0) as client:
                response = client.post(self.api_url, json=payload, headers=headers)
                response.raise_for_status()
                
                data = response.json()
                content = data["choices"][0]["message"]["content"]
                
                # распарс json
                result = json.loads(content)
                return result
                
        except json.JSONDecodeError:
            # Если модель вернула не JSON — вытаскиваем из текста
            try:
                start = content.find('{')
                end = content.rfind('}') + 1
                if start != -1 and end != -1:
                    return json.loads(content[start:end])
            except:
                pass
            return {}
        except Exception as e:
            print(f"Ошибка при обращении к LLM: {e}")
            return {}