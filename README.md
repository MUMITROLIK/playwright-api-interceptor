# Telegram WebApp Token Interceptor

Скрипт для автоматического получения токенов авторизации из Telegram WebApp.

## Что это?

Многие Telegram боты используют WebApp для своих интерфейсов. При открытии такого приложения происходит авторизация, и бот получает токен для работы с API. Этот токен обычно недоступен напрямую, но его можно перехватить через браузер.

Скрипт автоматизирует этот процесс - открывает Telegram Web, запускает нужный бот и перехватывает токен из HTTP-запросов.

## Поддерживаемые платформы

- **MRKT** - маркетплейс NFT и подарков
- **Portals** - маркетплейс подарков
- Можно легко добавить другие WebApp

## Как работает

### MRKT
1. Открывает чат @mrkt в Telegram Web
2. Нажимает кнопку "Open"
3. Перехватывает ответ от `api.tgmrkt.io/api/v1/auth`
4. Извлекает токен из JSON
5. Сохраняет в config.json

```python
# Перехват через response listener
def capture_token(response):
    if "api.tgmrkt.io/api/v1/auth" in response.url:
        data = response.json()
        token = data.get('token')
```

### Portals
1. Открывает Telegram Web
2. Ищет @portals через поиск
3. Нажимает кнопку "Market"
4. Перехватывает заголовок `Authorization` из запроса к `portal-market.com/api/users/auth`
5. Сохраняет в config.json

```python
# Перехват через request listener
def capture_token(request):
    if "portal-market.com/api/users/auth" in request.url:
        token = request.headers.get("authorization")
```

## Установка

```bash
pip install playwright
playwright install chrome
```

## Использование

Обновить все токены:
```bash
python telegram_token_interceptor.py
```

Обновить конкретный токен:
```bash
python telegram_token_interceptor.py mrkt
python telegram_token_interceptor.py portals
```

## Структура config.json

```json
{
  "mrkt_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "portals_token": "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

## Использование токенов

После получения токенов их можно использовать для API-запросов:

```python
import requests
import json

with open("config.json", "r") as f:
    config = json.load(f)

# MRKT API
headers = {"Authorization": f"Bearer {config['mrkt_token']}"}
response = requests.get("https://api.tgmrkt.io/api/v1/gifts", headers=headers)

# Portals API
headers = {"Authorization": config['portals_token']}
response = requests.get("https://portal-market.com/api/gifts", headers=headers)
```

## Примеры использования

### Получить список подарков MRKT
```python
import requests
import json

with open("config.json") as f:
    token = json.load(f)["mrkt_token"]

headers = {"Authorization": f"Bearer {token}"}
response = requests.get("https://api.tgmrkt.io/api/v1/gifts", headers=headers)
gifts = response.json()

for gift in gifts:
    print(f"{gift['name']}: {gift['price']} TON")
```

### Получить профиль Portals
```python
import requests
import json

with open("config.json") as f:
    token = json.load(f)["portals_token"]

headers = {"Authorization": token}
response = requests.get("https://portal-market.com/api/users/me", headers=headers)
profile = response.json()

print(f"Balance: {profile['balance']} TON")
```

## Технические детали

### Playwright Event Listeners

Скрипт использует два типа перехвата:

**Response перехват** (для MRKT):
- Перехватывает HTTP-ответы
- Парсит JSON
- Извлекает токен из тела ответа

**Request перехват** (для Portals):
- Перехватывает HTTP-запросы
- Читает заголовки
- Извлекает токен из Authorization header

### Browser Context

Используется persistent context для сохранения сессии:
```python
context = p.chromium.launch_persistent_context(
    user_data_dir="./browser_data",
    channel="chrome",
    headless=False
)
```

Это позволяет:
- Сохранять авторизацию в Telegram
- Не логиниться каждый раз заново
- Работать с cookies и localStorage

## Важно

- Нужна активная сессия Telegram в браузере (при первом запуске нужно залогиниться)
- Токены имеют срок действия (обычно несколько дней)
- Рекомендуется обновлять токены раз в день
- Скрипт работает в видимом режиме (можно следить за процессом)

## Добавление новых платформ

Чтобы добавить поддержку нового WebApp:

1. Найти API endpoint, который возвращает токен
2. Определить, где токен находится (response body или request header)
3. Добавить функцию по аналогии с `update_mrkt_token()` или `update_portals_token()`

Пример:
```python
def update_newbot_token():
    with sync_playwright() as p:
        context = p.chromium.launch_persistent_context(
            user_data_dir=BROWSER_DATA_DIR,
            channel="chrome",
            headless=False
        )
        
        token = None
        page = context.new_page()
        
        def capture_token(response):
            nonlocal token
            if "api.newbot.com/auth" in response.url:
                data = response.json()
                token = data.get('access_token')
        
        page.on("response", capture_token)
        page.goto("https://web.telegram.org/k/#@newbot")
        # ... остальная логика
        
        return token
```

## Применение

Этот скрипт полезен для:
- Автоматизации работы с Telegram WebApp
- Мониторинга цен на маркетплейсах
- Арбитража между платформами
- Автоматической торговли
- Аналитики и сбора данных

## Отладка

Если токен не перехватывается:
1. Проверь, что Telegram Web авторизован
2. Убедись, что WebApp открывается
3. Посмотри в консоль браузера на ошибки
4. Увеличь таймауты (если интернет медленный)
5. Проверь, что API endpoint не изменился
