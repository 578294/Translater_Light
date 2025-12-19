
from fastapi import FastAPI, Request, HTTPException, Depends, requests
from fastapi.responses import HTMLResponse
import uvicorn
from config import PROXYAPI_KEY, PROXYAPI_BASE_URL

app = FastAPI()


class SimpleTranslator:
    def __init__(self):
        self.api_key = PROXYAPI_KEY
        self.base_url = PROXYAPI_BASE_URL
        self.model = "gpt-5-chat-latest"

    def translate(self, text: str):
        if any(c in 'абвгдеёжзийклмнопрстуфхцчшщъыьэюя' for c in text.lower()):
            source, target = 'русский', 'английский'
            lang_from, lang_to = 'rus', 'en'
        else:
            source, target = 'английский', 'русский'
            lang_from, lang_to = 'en', 'rus'

        prompt = f"""Переведи этот текст с {source} на {target}:\n\n{text}   
    """

        try:
            response = requests.post(
                f"{PROXYAPI_BASE_URL}/chat/completions",
                headers=headers,
                json={
                     "model": self.model,
                     "messages": [
                         {"role": "system", "content": "Ты переводчик. Переводи только текст"},
                         {"role": "user", "content": prompt}
                     ]
                 },
                timeout=30
                # headers={"Authorization": f"Bearer{PROXYAPI_KEY}"},
                # json={
                #     "model": self.model,
                #     "messages": [
                #         {"role": "system", "content": "Ты переводчик. Переводи только текст"},
                #         {"role": "user", "content": prompt}
                #     ]
                # },
                # timeout=10
            )

            if response.status_code == 200:
                translation = response.json()["choices"][0]["message"]["content"].strip()
                return f"{lang_from}:{lang_to}\n {translation}"
            else:
                return "Ошибка перевода"

        except:
            return "Ошибка соединения"


translator = SimpleTranslator()

html_template = """
<!DOCTYPE html>
<html>
<head>
    <title>Простой Переводчик</title>
    <style>
        body { font-family: Arial; max-width: 600px; margin: 40px auto; padding: 20px; }
        textarea { width: 100%; height: 100px; margin: 10px 0; padding: 10px; }
        button { padding: 10px 20px; background: #007bff; color: white; border: none; cursor: pointer; }
        .result { margin-top: 20px; padding: 15px; background: #f8f9fa; border-radius: 5px; }
    </style>
</head>
<body>
    <h1> Русско ↔ Англиский Переводчик</h1>

    <form method="post">
        <textarea name="text" placeholder="Введите текст на русском или английском..." required>{{ text }}</textarea>
        <br>
        <button type="submit">🔁 Перевести</button>
    </form>

    {% if result %}
    <div class="result">
        <h3>Результат:</h3>
        <p>{{ result }}</p>
    </div>
    {% endif %}
</body>
</html>
"""


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return html_template.replace("{{ text }}", "").replace("{{ result }}", "")

@app.post("/", response_class=HTMLResponse)
async def translate_text(request: Request):
    form_data = await request.form()
    text = form_data.get("text", "")

    if text:
        result = translator.translate(text)
        result_html = result.replace("\n", "<br>")
    else:
        result_html = ""

    response_html = html_template.replace("{{ text }}", text).replace("{{ result }}", result_html)
    return HTMLResponse(content=response_html)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)

