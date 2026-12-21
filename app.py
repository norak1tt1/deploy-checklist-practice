import os
import sqlite3
from fastapi import FastAPI
from fastapi.responses import HTMLResponse

app = FastAPI(title="Веб-приложение (Стенд проверки развёртывания)")
DB_FILE = "database.db"

def init_db():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("CREATE TABLE IF NOT EXISTS items (id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT)")
    conn.commit()
    conn.close()

init_db()

# 1. Веб-интерфейс (главная страница с визуальной проверкой связи с API)
@app.get("/", response_class=HTMLResponse, tags=["Интерфейс"])
def read_root():
    return """
    <!DOCTYPE html>
    <html lang="ru">
    <head>
        <meta charset="UTF-8">
        <title>Статус развёртывания приложения</title>
        <style>
            body { font-family: Arial, sans-serif; background: #f4f6f9; display: flex; justify-content: center; padding-top: 50px; }
            .card { background: white; padding: 30px; border-radius: 10px; box-shadow: 0 4px 12px rgba(0,0,0,0.1); width: 450px; }
            h2 { margin-top: 0; color: #333; }
            .status-box { padding: 15px; border-radius: 6px; background: #e8f5e9; color: #2e7d32; margin: 15px 0; font-weight: bold; }
            button { background: #1976d2; color: white; border: none; padding: 10px 18px; border-radius: 6px; cursor: pointer; font-size: 14px; }
            button:hover { background: #1565c0; }
            pre { background: #263238; color: #eceff1; padding: 12px; border-radius: 6px; font-size: 13px; overflow-x: auto; }
        </style>
    </head>
    <body>
        <div class="card">
            <h2>Панель мониторинга стенда</h2>
            <p>Фронтенд успешно загружен. Нажмите кнопку ниже, чтобы отправить живой запрос к API и базе данных:</p>
            <button onclick="checkApi()">Проверить связь с API (/health)</button>
            <div id="badge" class="status-box">Ожидание запроса...</div>
            <pre id="result">{ "info": "Нажмите кнопку для получения ответа от сервера" }</pre>
        </div>

        <script>
            async function checkApi() {
                const badge = document.getElementById('badge');
                const result = document.getElementById('result');
                try {
                    const response = await fetch('/health');
                    const data = await response.json();
                    badge.style.background = '#e8f5e9';
                    badge.style.color = '#2e7d32';
                    badge.innerText = 'Связь с API и БД установлена (HTTP ' + response.status + ')';
                    result.innerText = JSON.stringify(data, null, 2);
                } catch (err) {
                    badge.style.background = '#ffebee';
                    badge.style.color = '#c62828';
                    badge.innerText = 'Ошибка соединения с сервером';
                    result.innerText = err.toString();
                }
            }
        </script>
    </body>
    </html>
    """

# 2. API-маршрут проверки здоровья (Healthcheck)
@app.get("/health", tags=["API"])
def health_check():
    db_ok = os.path.exists(DB_FILE)
    return {
        "status": "ok" if db_ok else "error",
        "database": "connected" if db_ok else "missing",
        "api_version": "1.0.0"
    }
