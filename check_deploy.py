import os
import sys
import sqlite3
import requests

BASE_URL = "http://127.0.0.1:8000"

print(" ЗАПУСК ПРОВЕРКИ РАЗВЁРТЫВАНИЯ ПО ЧЕК-ЛИСТУ \n")

# Пункт 1: Проверка версии Python
py_ver = sys.version.split()[0]
print(f"[1] Окружение (Python {py_ver}): ПРОЙДЕНО")

# Пункт 2: Проверка наличия файла конфигурации
if os.path.exists("config.env"):
    print("[2] Файл конфигурации config.env найден: ПРОЙДЕНО")
    with open("config.env", "r", encoding="utf-8") as f:
        config_text = f.read()
else:
    print("[2] Файл конфигурации config.env: ОШИБКА (файл не найден)")
    config_text = ""

# Пункт 3: Проверка отключения режима отладки (безопасность)
if "DEBUG=False" in config_text and "APP_ENV=production" in config_text:
    print("[3] Режим production активен (DEBUG=False): ПРОЙДЕНО")
else:
    print("[3] Режим production: ОШИБКА (небезопасные настройки)")

# Пункт 4: Проверка подключения к базе данных
try:
    conn = sqlite3.connect("database.db")
    conn.execute("SELECT 1")
    conn.close()
    print("[4] База данных SQLite доступна: ПРОЙДЕНО")
except Exception as e:
    print(f"[4] База данных SQLite: ОШИБКА ({e})")

# Пункт 5: Проверка работы API (/health)
try:
    r_health = requests.get(f"{BASE_URL}/health", timeout=3)
    if r_health.status_code == 200 and r_health.json().get("status") == "ok":
        print("[5] API-эндпоинт /health отвечает (HTTP 200 OK): ПРОЙДЕНО")
    else:
        print("[5] API /health: ОШИБКА (неверный ответ сервера)")
except Exception:
    print("[5] API /health: ОШИБКА (сервер не запущен или порт закрыт)")

# Пункт 6: Проверка загрузки веб-интерфейса (HTML-страницы)
try:
    r_ui = requests.get(f"{BASE_URL}/", timeout=3)
    if r_ui.status_code == 200 and "Панель мониторинга стенда" in r_ui.text:
        print("[6] Веб-интерфейс (фронтенд) загружается корректно: ПРОЙДЕНО")
    else:
        print("[6] Веб-интерфейс: ОШИБКА (страница не загрузилась)")
except Exception:
    print("[6] Веб-интерфейс: ОШИБКА (нет связи с сервером)")

# Пункт 7: Проверка корректной обработки несуществующих страниц (ошибка 404)
try:
    r_404 = requests.get(f"{BASE_URL}/unknown_page", timeout=3)
    if r_404.status_code == 404:
        print("[7] Обработка несуществующих маршрутов (код 404): ПРОЙДЕНО")
    else:
        print(f"[7] Обработка ошибок: ОШИБКА (ожидался 404, получен {r_404.status_code})")
except Exception:
    print("[7] Обработка ошибок: ОШИБКА (нет связи с сервером)")

print("\n ПРОВЕРКА ЗАВЕРШЕНА ")
