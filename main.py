from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse
import uvicorn
import requests
from config import PROXYAPI_KEY, PROXYAPI_BASE_URL

app = FastAPI()


class SimpleTranslator:
    def __init__(self):
        self.api_key = PROXYAPI_KEY
        self.base_url = PROXYAPI_BASE_URL
        self.model = "gpt-5-chat-latest"

    def translate(self, text: str):
        if not text:
            return ""

        if any(c in 'абвгдеёжзийклмнопрстуфхцчшщъыьэюя' for c in text.lower()):
            source, target = 'русский', 'английский'
            lang_from, lang_to = 'Русский', 'Английский'
        else:
            source, target = 'английский', 'русский'
            lang_from, lang_to = 'Английский', 'Русский'

        prompt = f"""Переведи этот текст с {source} на {target}:\n\n{text}"""

        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }

            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json={
                    "model": self.model,
                    "messages": [
                        {"role": "system",
                         "content": "Ты профессиональный переводчик. Переводи только текст без комментариев."},
                        {"role": "user", "content": prompt}
                    ],
                    "max_tokens": 1000
                },
                timeout=30
            )

            if response.status_code == 200:
                translation = response.json()["choices"][0]["message"]["content"].strip()
                return f"{lang_from} → {lang_to}\n\n{translation}"
            else:
                return f" Ошибка API: {response.status_code}"

        except Exception as e:
            return f" Ошибка соединения: {str(e)}"


translator = SimpleTranslator()

html_template = """
<!DOCTYPE html>
<html>
<head>
    <title>Простой Переводчик</title>
    <style>
        body { 
            font-family: Arial, sans-serif; 
            max-width: 600px; 
            margin: 40px auto; 
            padding: 20px; 
            background-color: #f5f5f5;
        }
        h1 {
            text-align: center;
            color: #333;
        }
        textarea { 
            width: 100%; 
            height: 120px; 
            margin: 10px 0; 
            padding: 10px; 
            border: 1px solid #ddd;
            border-radius: 5px;
            font-size: 16px;
            resize: vertical;
        }
        button { 
            padding: 12px 30px; 
            background: #007bff; 
            color: white; 
            border: none; 
            cursor: pointer; 
            border-radius: 5px;
            font-size: 16px;
            width: 100%;
        }
        button:hover {
            background: #0056b3;
        }
        .result { 
            margin-top: 25px; 
            padding: 20px; 
            background: white; 
            border-radius: 5px;
            border: 1px solid #ddd;
            white-space: pre-line;
        }
        .language {
            color: #666;
            font-size: 14px;
            margin-bottom: 5px;
        }
        .translation {
            font-size: 18px;
            line-height: 1.6;
        }
    </style>
</head>
<body>
    <h1>🔤 Русско-Английский Переводчик</h1>

    <form method="post">
        <textarea name="text" placeholder="Введите текст на русском или английском..." required>{{ text }}</textarea>
        <br>
        <button type="submit">🔁 Перевести</button>
    </form>

    {% if result %}
    <div class="result">
        <h3>Результат перевода:</h3>
        <div class="translation">{{ result }}</div>
    </div>
    {% endif %}
</body>
</html>
"""


@app.get("/", response_class=HTMLResponse)
async def home():
    return HTMLResponse(content=html_template.replace("{{ text }}", "").replace("{{ result }}", ""))


@app.post("/", response_class=HTMLResponse)
async def translate_text(text: str = Form("")):
    if text:
        result = translator.translate(text)
        result_html = result.replace("\n", "<br>")
    else:
        result = ""
        result_html = ""

    response_html = html_template.replace("{{ text }}", text).replace("{{ result }}", result_html)
    return HTMLResponse(content=response_html)


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)