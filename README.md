# Kerfus URL Shortener

Telegram-бот и веб-сервер на Python для сокращения ссылок со статистикой.

## Технологический стек

* **Бот:** Aiogram 3.29
* **Веб-сервер для редиректов:** FastAPI
* **База данных:** PostgreSQL (запущена на хосте)
* **ORM:** SQLAlchemy 2.0 (Async)
* **Контейнеризация:** Docker (сетевой режим `host`)


## Инструкция по запуску

### 1. Клонирование проекта
```bash
git clone [https://github.com/furor4/URL_Shortener_Bot.git](https://github.com/furor4/URL_Shortener_Bot.git)
cd URL_Shortener_Bot
```


### 2. Настройка окружения (`.env`)

Переименуйте файл `.env.example` в корне проекта в `.env` и заполните свои данные.
*Так как контейнеры работают в режиме `network_mode: "host"`, для подключения к локальному PostgreSQL используйте адрес `127.0.0.1`:*

```ini
TOKEN='токен_вашего_бота'
DATABASE_URL=postgresql+asyncpg://юзер:пароль@127.0.0.1:5432/имя_базы
BASE_URL='https://ваш_домен_или_ip'
```

### 3. Запуск через Docker Compose

Соберите и запустите контейнеры бота и веб-сервера в фоновом режиме:

```bash
docker compose up -d --build
```

### Контакты

*   **_Telegram разработчика:_** https://t.me/virrologist
*   **_Telegram бота:_** https://t.me/kerfus_shortener_bot
