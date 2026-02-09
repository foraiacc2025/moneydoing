# MoneyDoing — Автоматизированный магазин цифровых продуктов

Полностью автоматический магазин для продажи цифровых товаров с приемом платежей через ЮKassa.

## 🚀 Возможности

- **Автоматический прием платежей** через ЮKassa
- **Мгновенная доставка** товара на email
- **Аналитика и статистика** продаж в реальном времени
- **Telegram-уведомления** о новых продажах
- **Демо-режим** для тестирования без настройки платежей

## 📦 Стек технологий

- **Backend:** FastAPI + Python 3.11+
- **База данных:** SQLite (asyncio)
- **Платежи:** ЮKassa API
- **Email:** SMTP (Gmail/Yandex/etc)
- **Уведомления:** Telegram Bot API

## 🛠 Установка и запуск

### 1. Клонирование и установка

```bash
git clone <repository>
cd moneydoing
pip install -e .
```

### 2. Настройка окружения

```bash
cp .env.example .env
```

Отредактируйте `.env` файл:

```env
# Основные настройки
APP_NAME="PromptBundle Pro"
APP_URL="https://yourdomain.com"  # Замените на ваш домен
SECRET_KEY="your-random-secret-key-min-32-characters"

# Продукт
PRODUCT_NAME="500 AI-промптов для профессионалов"
PRODUCT_PRICE=2490
PRODUCT_CURRENCY=RUB

# ЮKassa (получите на https://yookassa.ru/)
YOOKASSA_SHOP_ID=your_shop_id
YOOKASSA_SECRET_KEY=your_secret_key

# Email (для доставки продукта)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your@gmail.com
SMTP_PASSWORD=your_app_password
SMTP_FROM="PromptBundle Pro <noreply@yourdomain.com>"

# Telegram (опционально)
TELEGRAM_BOT_TOKEN=your_bot_token
TELEGRAM_ADMIN_CHAT_ID=your_chat_id
```

### 3. Запуск сервера

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Или в режиме разработки с авто-перезагрузкой:

```bash
uvicorn app.main:app --reload
```

## 📋 Структура проекта

```
moneydoing/
├── app/
│   ├── main.py          # Основное приложение FastAPI
│   ├── config.py        # Конфигурация и настройки
│   ├── database.py      # Модели БД и сессии
│   ├── payments.py      # Интеграция с ЮKassa
│   └── delivery.py      # Email и Telegram
├── templates/
│   ├── index.html       # Лендинг страница
│   ├── success.html     # Страница после оплаты
│   └── dashboard.html   # Админ-панель со статистикой
├── static/              # Статические файлы (CSS, JS, изображения)
├── output/              # Цифровые продукты для продажи
│   └── prompt_bundle_pro.md
├── data/                # База данных SQLite
└── .env                 # Конфигурация (не коммитить!)
```

## 🎯 Основные эндпоинты

- `GET /` — Лендинг страница с формой заказа
- `POST /api/order` — Создание заказа и перенаправление на оплату
- `GET /success/{order_id}` — Страница после успешной оплаты
- `GET /download/{token}` — Скачивание оплаченного продукта
- `POST /webhook/yookassa` — Webhook для подтверждения оплаты от ЮKassa
- `GET /dashboard` — Админ-панель со статистикой
- `GET /api/stats` — API статистики (JSON)

## 🔧 Настройка ЮKassa

1. Зарегистрируйтесь на https://yookassa.ru/
2. Получите `shop_id` и `secret_key`
3. Настройте webhook URL: `https://yourdomain.com/webhook/yookassa`
4. Добавьте ключи в `.env`

## 📧 Настройка Email (Gmail)

1. Включите двухфакторную аутентификацию в Google аккаунте
2. Создайте App Password: https://myaccount.google.com/apppasswords
3. Используйте этот пароль в `SMTP_PASSWORD`

## 🤖 Настройка Telegram уведомлений

1. Создайте бота через @BotFather
2. Получите токен бота
3. Узнайте свой chat_id (отправьте `/start` боту @userinfobot)
4. Добавьте в `.env`:
   - `TELEGRAM_BOT_TOKEN`
   - `TELEGRAM_ADMIN_CHAT_ID`

## 📊 Демо-режим

Если ЮKassa не настроена, приложение работает в демо-режиме:
- Создается фейковый платеж
- Сразу перенаправляет на страницу успеха
- Идеально для тестирования UI/UX

## 🚀 Деплой

### На VPS (Ubuntu/Debian)

```bash
# Установка зависимостей
sudo apt update
sudo apt install python3.11 python3-pip nginx

# Клонирование и настройка
git clone <repository>
cd moneydoing
pip install -e .

# Создание systemd сервиса
sudo nano /etc/systemd/system/moneydoing.service
```

Содержимое сервиса:

```ini
[Unit]
Description=MoneyDoing Store
After=network.target

[Service]
User=www-data
WorkingDirectory=/var/www/moneydoing
Environment="PATH=/usr/local/bin"
ExecStart=/usr/local/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000

[Install]
WantedBy=multi-user.target
```

```bash
# Запуск
sudo systemctl enable moneydoing
sudo systemctl start moneydoing

# Настройка Nginx
sudo nano /etc/nginx/sites-available/moneydoing
```

Конфигурация Nginx:

```nginx
server {
    listen 80;
    server_name yourdomain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

```bash
sudo ln -s /etc/nginx/sites-available/moneydoing /etc/nginx/sites-enabled/
sudo systemctl restart nginx
```

## 📈 Мониторинг

- **Статистика:** `/dashboard`
- **Логи:** `journalctl -u moneydoing -f`
- **БД:** `data/store.db` (используйте SQLite Browser)

## 🔐 Безопасность

- Всегда используйте HTTPS в продакшене
- Храните `.env` в безопасном месте
- Не коммитьте секретные ключи
- Регулярно делайте бэкап БД

## 💰 Рекомендации по масштабированию

Для достижения 50,000₽/день (≈20 продаж по 2490₽):

1. **Трафик:** Запустите рекламу в Яндекс.Директ, Google Ads, VK
2. **Конверсия:** Оптимизируйте лендинг (A/B тесты)
3. **Продукт:** Создайте больше продуктов разной ценовой категории
4. **Email-маркетинг:** Собирайте базу и делайте рассылки
5. **SEO:** Создайте блог с полезным контентом
6. **Партнерская программа:** Предлагайте комиссию за привлечение клиентов

## 📝 Лицензия

MIT License

## 🤝 Поддержка

Если возникли вопросы, создайте Issue в репозитории.

---

Made with ❤️ for automated digital sales