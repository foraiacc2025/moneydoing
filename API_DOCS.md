# MoneyDoing API — Техническая документация

## 📡 API Endpoints

### 1. Landing Page

**Endpoint:** `GET /`

**Описание:** Главная страница магазина с формой заказа

**Response:** HTML страница

**Используемые переменные:**
- `product_name` — название продукта
- `product_price` — цена продукта
- `app_name` — название приложения

---

### 2. Создание заказа

**Endpoint:** `POST /api/order`

**Описание:** Создает новый заказ и возвращает URL для оплаты

**Request Body:**
```json
{
  "email": "user@example.com"
}
```

**Response Success (200):**
```json
{
  "redirect_url": "https://yookassa.ru/checkout/payments/...",
  "order_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890"
}
```

**Response Error (400):**
```json
{
  "detail": "Invalid email format"
}
```

**Примечание:** 
- Автоматически создает запись в БД
- Инициирует платеж через ЮKassa
- Обновляет статистику visits/orders

---

### 3. Страница успеха

**Endpoint:** `GET /success/{order_id}`

**Описание:** Страница после оплаты (успешной или в процессе)

**Parameters:**
- `order_id` (path) — UUID заказа

**Response:** HTML страница

**Логика:**
1. Проверяет статус заказа в БД
2. Если `pending` — проверяет статус в ЮKassa
3. Если оплачен — отправляет email с продуктом
4. Отправляет уведомление в Telegram
5. Обновляет статус на `delivered`

---

### 4. Демо-оплата (для тестирования)

**Endpoint:** `GET /demo-payment/{order_id}`

**Описание:** Имитация успешной оплаты (работает без настройки ЮKassa)

**Parameters:**
- `order_id` (path) — UUID заказа

**Response:** Redirect на `/success/{order_id}`

---

### 5. Скачивание продукта

**Endpoint:** `GET /download/{token}`

**Описание:** Скачивание оплаченного цифрового продукта

**Parameters:**
- `token` (path) — уникальный токен из email

**Response Success (200):**
- Content-Type: `application/pdf` или `text/markdown`
- File download

**Response Error (404):**
```json
{
  "detail": "Ссылка недействительна"
}
```

**Response Error (403):**
```json
{
  "detail": "Заказ не оплачен"
}
```

**Примечание:** 
- Токен генерируется при создании заказа
- Отмечает `downloaded=True` в БД

---

### 6. Webhook ЮKassa

**Endpoint:** `POST /webhook/yookassa`

**Описание:** Обработка уведомлений от ЮKassa о статусе платежей

**Request Body (пример):**
```json
{
  "event": "payment.succeeded",
  "object": {
    "id": "2c0b05c7-000f-5000-9000-163f8ad1fa9e",
    "status": "succeeded",
    "amount": {
      "value": "2490.00",
      "currency": "RUB"
    },
    "metadata": {
      "order_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
      "email": "user@example.com"
    }
  }
}
```

**Response:**
```json
{
  "status": "ok"
}
```

**Обрабатываемые события:**
- `payment.succeeded` — успешная оплата
- `payment.canceled` — отмена платежа
- `payment.waiting_for_capture` — ожидание подтверждения

**Логика:**
1. Находит заказ по `payment_id`
2. Обновляет статус на `paid`
3. Отправляет продукт на email
4. Уведомляет в Telegram
5. Меняет статус на `delivered`
6. Обновляет статистику

---

### 7. API Статистики

**Endpoint:** `GET /api/stats`

**Описание:** Получение статистики продаж в JSON

**Response:**
```json
{
  "today": {
    "date": "2024-02-09",
    "visits": 150,
    "orders": 5,
    "revenue": 12450,
    "conversion": 3.3
  },
  "total": {
    "revenue": 498000,
    "orders": 200,
    "avg_check": 2490
  },
  "daily": [
    {
      "date": "2024-02-09",
      "visits": 150,
      "orders": 5,
      "revenue": 12450
    },
    {
      "date": "2024-02-08",
      "visits": 120,
      "orders": 4,
      "revenue": 9960
    }
  ]
}
```

**Поля:**
- `today.visits` — посещений сегодня
- `today.orders` — оплаченных заказов
- `today.revenue` — доход в рублях
- `today.conversion` — конверсия в %
- `total.revenue` — общий доход за все время
- `total.orders` — всего оплачено заказов
- `total.avg_check` — средний чек
- `daily` — массив за последние 30 дней

---

### 8. Dashboard

**Endpoint:** `GET /dashboard`

**Описание:** Админ-панель со статистикой (HTML)

**Response:** HTML страница с графиками

**Функционал:**
- Карточки с ключевыми метриками
- Таблица за 30 дней
- Автообновление каждые 30 секунд

---

## 🗄 Модели базы данных

### Order (Заказ)

```python
class Order:
    id: str              # UUID
    email: str           # Email покупателя
    amount: int          # Сумма в рублях
    currency: str        # RUB
    status: str          # pending|paid|delivered|failed
    payment_id: str      # ID платежа в ЮKassa
    download_token: str  # Токен для скачивания
    downloaded: bool     # Скачан ли продукт
    created_at: datetime
    paid_at: datetime
    delivered_at: datetime
    ip_address: str      # IP покупателя
    user_agent: str      # User agent
    utm_source: str      # UTM метки
    utm_medium: str
    utm_campaign: str
    notes: str           # Заметки
```

**Статусы:**
- `pending` — создан, ожидает оплаты
- `paid` — оплачен
- `delivered` — доставлен (email отправлен)
- `failed` — ошибка

---

### DailyStats (Дневная статистика)

```python
class DailyStats:
    date: str              # YYYY-MM-DD (primary key)
    visits: int            # Посещений лендинга
    orders_created: int    # Создано заказов
    orders_paid: int       # Оплачено заказов
    revenue: int           # Доход в рублях
    conversion_rate: float # Конверсия (0.0-1.0)
```

---

## 🔌 Интеграции

### ЮKassa (Платежи)

**Библиотека:** `yookassa` (Python SDK)

**Настройка:**
```python
from yookassa import Configuration

Configuration.account_id = "shop_id"
Configuration.secret_key = "secret_key"
```

**Создание платежа:**
```python
from yookassa import Payment

payment = Payment.create({
    "amount": {"value": "2490.00", "currency": "RUB"},
    "confirmation": {
        "type": "redirect",
        "return_url": "https://site.com/success/order_id"
    },
    "capture": True,
    "description": "Product name",
    "metadata": {"order_id": "...", "email": "..."},
    "receipt": {...}  # Чек для 54-ФЗ
})
```

**Проверка статуса:**
```python
payment = Payment.find_one(payment_id)
status = payment.status  # pending|succeeded|canceled
```

---

### Email (SMTP)

**Библиотека:** `smtplib` (встроенная)

**Пример отправки:**
```python
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

msg = MIMEMultipart("alternative")
msg["Subject"] = "Ваш заказ"
msg["From"] = "noreply@site.com"
msg["To"] = "user@example.com"
msg.attach(MIMEText(html, "html"))

with smtplib.SMTP("smtp.gmail.com", 587) as server:
    server.starttls()
    server.login("user", "password")
    server.sendmail("from", "to", msg.as_string())
```

---

### Telegram Bot

**Библиотека:** `httpx` (для HTTP запросов)

**Отправка сообщения:**
```python
import httpx

url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
data = {
    "chat_id": ADMIN_CHAT_ID,
    "text": "💰 Новая продажа!",
    "parse_mode": "HTML"
}

async with httpx.AsyncClient() as client:
    await client.post(url, json=data)
```

---

## ⚙️ Конфигурация (.env)

```bash
# Основное
APP_NAME="PromptBundle Pro"
APP_URL="https://yourdomain.com"
SECRET_KEY="random-secret-key-32-chars-min"

# Продукт
PRODUCT_NAME="500 AI-промптов для профессионалов"
PRODUCT_PRICE=2490
PRODUCT_CURRENCY=RUB

# ЮKassa
YOOKASSA_SHOP_ID=123456
YOOKASSA_SECRET_KEY=live_abc123xyz

# Email
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your@gmail.com
SMTP_PASSWORD=app_password
SMTP_FROM="Shop <noreply@site.com>"

# Telegram
TELEGRAM_BOT_TOKEN=123456:ABC-DEF123
TELEGRAM_ADMIN_CHAT_ID=123456789

# База данных
DATABASE_URL=sqlite+aiosqlite:///./data/store.db
```

---

## 🧪 Тестирование

### Локальный запуск

```bash
# Установка
pip install -e .

# Копирование конфига
cp .env.example .env

# Запуск
uvicorn app.main:app --reload
```

### Тестирование API

```bash
# Статистика
curl http://localhost:8000/api/stats

# Создание заказа
curl -X POST http://localhost:8000/api/order \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com"}'

# Проверка лендинга
curl http://localhost:8000/
```

---

## 📊 Мониторинг

### Логирование

Используется библиотека `loguru`:

```python
from loguru import logger

logger.info("Заказ создан: {}", order_id)
logger.error("Ошибка оплаты: {}", error)
logger.warning("SMTP не настроен")
```

### Метрики для отслеживания

- **Uptime** — время работы сервера
- **Response time** — скорость ответа API
- **Error rate** — процент ошибок
- **Conversion** — конверсия landing → order → paid
- **Revenue** — доход за период
- **CAC** — стоимость привлечения клиента

---

## 🔐 Безопасность

### Checklist

- [ ] HTTPS (SSL-сертификат)
- [ ] Валидация email (Pydantic)
- [ ] Rate limiting (защита от DDoS)
- [ ] CORS настройка
- [ ] Secrets не в коде (.env)
- [ ] SQL Injection защита (SQLAlchemy ORM)
- [ ] XSS защита (Jinja2 auto-escape)
- [ ] CSRF токены

### Рекомендации

1. Используйте сильные `SECRET_KEY` (>32 символов)
2. Регулярно обновляйте зависимости
3. Делайте бэкапы БД
4. Мониторьте логи на подозрительную активность
5. Используйте Cloudflare для защиты от DDoS

---

## 📖 Дополнительные ресурсы

- [FastAPI Docs](https://fastapi.tiangolo.com/)
- [ЮKassa API](https://yookassa.ru/developers/api)
- [SQLAlchemy Docs](https://docs.sqlalchemy.org/)
- [Uvicorn Docs](https://www.uvicorn.org/)

---

**Версия:** 1.0.0  
**Дата:** 2024-02-09  
**Автор:** MoneyDoing Team
