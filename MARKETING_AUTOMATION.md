# План внедрения аналитики и автоматизации маркетинга

## 📊 Фаза 1: Базовая аналитика (Неделя 1)

### Яндекс.Метрика

**Установка:**
```html
<!-- В templates/index.html, success.html, dashboard.html -->
<script>
   (function(m,e,t,r,i,k,a){m[i]=m[i]||function(){(m[i].a=m[i].a||[]).push(arguments)};
   m[i].l=1*new Date();k=e.createElement(t),a=e.getElementsByTagName(t)[0],k.async=1,k.src=r,a.parentNode.insertBefore(k,a)})
   (window, document, "script", "https://mc.yandex.ru/metrika/tag.js", "ym");

   ym(COUNTER_ID, "init", {
        clickmap:true,
        trackLinks:true,
        accurateTrackBounce:true,
        webvisor:true,
        ecommerce:"dataLayer"
   });
</script>
```

**Цели для отслеживания:**
1. Клик на кнопку "Купить"
2. Ввод email
3. Переход на страницу оплаты
4. Успешная оплата
5. Скачивание файла

**Код отслеживания цели:**
```javascript
// При клике на "Купить"
ym(COUNTER_ID, 'reachGoal', 'click_buy');

// При успешной оплате
ym(COUNTER_ID, 'reachGoal', 'purchase', {
    order_price: 2490,
    currency: "RUB"
});
```

### Google Analytics 4

**Установка:**
```html
<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-XXXXXXXXXX"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());
  gtag('config', 'G-XXXXXXXXXX');
</script>
```

**События для отслеживания:**
```javascript
// Начало оформления
gtag('event', 'begin_checkout', {
  currency: 'RUB',
  value: 2490
});

// Покупка
gtag('event', 'purchase', {
  transaction_id: order_id,
  value: 2490,
  currency: 'RUB',
  items: [{
    item_name: 'PromptBundle Pro',
    price: 2490,
    quantity: 1
  }]
});
```

---

## 🎯 Фаза 2: Расширенное отслеживание (Неделя 2)

### UTM-параметры

**Реализация в БД:**
```python
# app/main.py
@app.post("/api/order")
async def create_order(
    data: CreateOrderRequest,
    request: Request,
    session: AsyncSession = Depends(get_session),
):
    # Извлечение UTM из query params
    utm_source = request.query_params.get("utm_source")
    utm_medium = request.query_params.get("utm_medium")
    utm_campaign = request.query_params.get("utm_campaign")
    
    order = Order(
        email=data.email,
        utm_source=utm_source,
        utm_medium=utm_medium,
        utm_campaign=utm_campaign,
        # ... остальные поля
    )
```

**Примеры UTM-ссылок:**
```
# Яндекс.Директ
https://yourdomain.com/?utm_source=yandex&utm_medium=cpc&utm_campaign=prompts_search

# VK Реклама
https://yourdomain.com/?utm_source=vk&utm_medium=cpc&utm_campaign=targeting_marketers

# Email-рассылка
https://yourdomain.com/?utm_source=email&utm_medium=newsletter&utm_campaign=weekly_digest

# Органика (SEO)
https://yourdomain.com/?utm_source=google&utm_medium=organic&utm_campaign=blog_post
```

### Pixel-трекинг (ретаргетинг)

**VK Pixel:**
```html
<script>
!function(){var t=document.createElement("script");t.type="text/javascript",
t.async=!0,t.src='https://vk.com/js/api/openapi.js?169',
t.onload=function(){VK.Retargeting.Init("VK-RTRG-XXXXX-XXXXX"),
VK.Retargeting.Hit()},document.head.appendChild(t)}();
</script>

<!-- При покупке -->
<script>
VK.Retargeting.Event('purchase');
</script>
```

**Facebook/Meta Pixel:**
```html
<script>
!function(f,b,e,v,n,t,s)
{if(f.fbq)return;n=f.fbq=function(){n.callMethod?
n.callMethod.apply(n,arguments):n.queue.push(arguments)};
if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';
n.queue=[];t=b.createElement(e);t.async=!0;
t.src=v;s=b.getElementsByTagName(e)[0];
s.parentNode.insertBefore(t,s)}(window, document,'script',
'https://connect.facebook.net/en_US/fbevents.js');
fbq('init', 'YOUR_PIXEL_ID');
fbq('track', 'PageView');
</script>

<!-- При покупке -->
<script>
fbq('track', 'Purchase', {
  value: 2490,
  currency: 'RUB'
});
</script>
```

---

## 📧 Фаза 3: Email-автоматизация (Неделя 3)

### Email-воронка

**Сценарий 1: Брошенная корзина**
```
1. Создан заказ, но не оплачен
2. Через 1 час → письмо: "Завершите оформление заказа"
3. Через 24 часа → письмо: "Скидка 10% на ваш заказ"
4. Через 3 дня → письмо: "Последний шанс! Скидка 15%"
```

**Реализация:**
```python
# Celery task или cron job
async def check_abandoned_orders():
    now = datetime.now(timezone.utc)
    one_hour_ago = now - timedelta(hours=1)
    
    orders = await session.execute(
        select(Order)
        .where(Order.status == "pending")
        .where(Order.created_at < one_hour_ago)
        .where(Order.abandoned_email_sent == False)
    )
    
    for order in orders:
        await send_abandoned_cart_email(order.email, order.id)
        order.abandoned_email_sent = True
        await session.commit()
```

**Сценарий 2: Post-purchase (после покупки)**
```
1. Оплата → мгновенно: письмо с продуктом
2. Через 3 дня → "Как вам промпты? Оставьте отзыв"
3. Через 7 дней → "5 способов использовать AI-промпты"
4. Через 14 дней → "Новые промпты: Premium Pack со скидкой 20%"
5. Через 30 дней → "Станьте партнером и зарабатывайте 20%"
```

**Сценарий 3: Lead nurturing (прогрев лида)**
```
День 0: Скачал бесплатный промпт
День 1: "5 советов по работе с AI"
День 3: "Кейс: Как AI помог увеличить продажи на 300%"
День 5: "Полный сборник 500 промптов со скидкой"
День 7: "Последний день скидки 10%"
```

### Интеграция с email-сервисом

**Варианты:**
1. **SendPulse** — российский, есть бесплатный план
2. **Unisender** — российский, для email + SMS
3. **Mailchimp** — международный (может быть недоступен)

**Пример интеграции (SendPulse API):**
```python
import httpx

async def add_to_email_list(email: str, name: str = ""):
    url = "https://api.sendpulse.com/addressbooks/{list_id}/emails"
    headers = {"Authorization": f"Bearer {ACCESS_TOKEN}"}
    data = {
        "emails": [{
            "email": email,
            "variables": {"name": name}
        }]
    }
    async with httpx.AsyncClient() as client:
        await client.post(url, json=data, headers=headers)
```

---

## 🤖 Фаза 4: Чат-бот поддержки (Неделя 4)

### Telegram-бот для клиентов

**Функционал:**
1. Ответы на FAQ
2. Проверка статуса заказа по email
3. Помощь с использованием промптов
4. Прием обращений в поддержку

**Команды:**
- `/start` — приветствие + меню
- `/order` — проверить статус заказа
- `/help` — FAQ
- `/support` — связь с администратором

**Реализация (python-telegram-bot):**
```python
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler

async def start(update: Update, context):
    await update.message.reply_text(
        "👋 Добро пожаловать в PromptBundle Pro!\n\n"
        "Выберите действие:\n"
        "/order - Проверить заказ\n"
        "/help - Помощь\n"
        "/support - Связаться с нами"
    )

async def check_order(update: Update, context):
    await update.message.reply_text("Введите email заказа:")
    # Далее обработка ответа

app = Application.builder().token(BOT_TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("order", check_order))
app.run_polling()
```

### Интеграция с сайтом (Web Widget)

**Jivosite / Carrot quest / Callibri:**
- Онлайн-чат на сайте
- Сбор контактов
- Автоматические сообщения

---

## 📈 Фаза 5: A/B тестирование (Неделя 5-6)

### Что тестировать?

**Элементы лендинга:**
1. Заголовок (5 вариантов)
2. Цена (2490₽ vs 2990₽ vs 1990₽)
3. Цвет кнопки CTA
4. Текст кнопки ("Купить" vs "Получить промпты" vs "Заказать")
5. Расположение формы
6. Социальные доказательства (отзывы, счетчик покупок)

**Инструменты:**
- **Google Optimize** (бесплатно)
- **VWO** (платно)
- **Собственная реализация**

**Простая реализация на FastAPI:**
```python
import random

@app.get("/", response_class=HTMLResponse)
async def landing_page(request: Request):
    # A/B тест: 2 варианта кнопки
    variant = random.choice(["A", "B"])
    
    button_text = "Купить за 2490₽" if variant == "A" else "Получить промпты"
    
    return templates.TemplateResponse("index.html", {
        "request": request,
        "button_text": button_text,
        "variant": variant
    })
```

---

## 💰 Фаза 6: Партнерская программа (Неделя 7-8)

### Структура

**Механика:**
1. Партнер получает уникальную реферальную ссылку
2. При покупке по ссылке — 20% комиссии партнеру
3. Выплаты раз в месяц (мин. сумма 5,000₽)

**Реализация:**

**Модель БД:**
```python
class Partner(Base):
    __tablename__ = "partners"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)
    referral_code = Column(String, unique=True)
    commission_rate = Column(Float, default=0.20)  # 20%
    balance = Column(Integer, default=0)
    total_earned = Column(Integer, default=0)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

class Referral(Base):
    __tablename__ = "referrals"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    partner_id = Column(String, ForeignKey("partners.id"))
    order_id = Column(String, ForeignKey("orders.id"))
    commission_amount = Column(Integer)
    paid = Column(Boolean, default=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
```

**Эндпоинт:**
```python
@app.get("/ref/{referral_code}")
async def referral_redirect(referral_code: str, response: Response):
    # Сохраняем в cookie
    response.set_cookie("ref", referral_code, max_age=30*24*3600)
    return RedirectResponse(url="/")

@app.post("/api/order")
async def create_order(request: Request, ...):
    referral_code = request.cookies.get("ref")
    
    if referral_code:
        partner = await get_partner_by_code(referral_code)
        if partner:
            order.referral_partner_id = partner.id
```

**Лендинг для партнеров:**
```html
<!-- /partner -->
<h1>Зарабатывайте с PromptBundle Pro</h1>
<p>Получайте 20% с каждой продажи</p>

<ul>
  <li>Продукт: 500 AI-промптов за 2490₽</li>
  <li>Ваша комиссия: 498₽ с каждой продажи</li>
  <li>10 продаж = 4,980₽</li>
  <li>50 продаж = 24,900₽</li>
</ul>

<form>
  <input type="email" placeholder="Ваш email">
  <input type="text" placeholder="Имя">
  <button>Стать партнером</button>
</form>
```

---

## 🎨 Фаза 7: Контент-маркетинг (Неделя 9-12)

### Telegram-канал

**Контент-план:**
- Понедельник: бесплатный промпт недели
- Вторник: новость из мира AI
- Среда: кейс использования
- Четверг: лайфхак по работе с AI
- Пятница: Friday Fun (развлекательный контент)
- Выходные: опросы, конкурсы

**Автоматизация:**
```python
# Scheduled posts через Telegram Bot API
import schedule

def post_to_channel():
    message = get_weekly_prompt()
    bot.send_message(chat_id=CHANNEL_ID, text=message)

schedule.every().monday.at("10:00").do(post_to_channel)
```

### SEO-блог

**Темы статей:**
1. "50 лучших промптов для ChatGPT в 2024"
2. "Как использовать AI для автоматизации маркетинга"
3. "Claude vs ChatGPT vs Gemini: сравнение"
4. "Промпт-инжиниринг для начинающих"
5. "Как заработать на AI: 10 способов"

**Инструменты:**
- **KeyCollector** — сбор семантики
- **Ahrefs/SEMrush** — анализ конкурентов
- **ChatGPT** — генерация черновиков статей

### YouTube-канал

**Форматы:**
1. Туториалы (5-10 мин)
2. Обзоры AI-инструментов
3. Кейсы использования промптов
4. Интервью с экспертами
5. Shorts (до 60 сек)

---

## 📊 Метрики для отслеживания

### Dashboard KPI

```python
# app/main.py — эндпоинт расширенной аналитики

@app.get("/api/analytics")
async def analytics(session: AsyncSession = Depends(get_session)):
    # CAC (Customer Acquisition Cost)
    total_ad_spend = 50000  # из рекламного кабинета
    total_customers = await count_paid_orders()
    cac = total_ad_spend / total_customers if total_customers > 0 else 0
    
    # LTV (Lifetime Value)
    avg_order_value = 2490
    repeat_rate = 0.15  # 15% покупают повторно
    ltv = avg_order_value * (1 + repeat_rate)
    
    # ROI
    roi = ((ltv - cac) / cac) * 100 if cac > 0 else 0
    
    return {
        "cac": round(cac),
        "ltv": round(ltv),
        "roi": round(roi, 1),
        "payback_period": round(cac / (ltv / 30), 1)  # дни
    }
```

---

## ✅ Чеклист внедрения

### Неделя 1: Аналитика
- [ ] Яндекс.Метрика установлена
- [ ] Google Analytics установлен
- [ ] Цели настроены
- [ ] Ecommerce tracking работает

### Неделя 2: Трекинг
- [ ] UTM-параметры в БД
- [ ] VK Pixel установлен
- [ ] Facebook Pixel установлен
- [ ] Google Ads Conversion tracking

### Неделя 3: Email
- [ ] Email-сервис подключен
- [ ] Воронка брошенных корзин
- [ ] Post-purchase серия
- [ ] Welcome-серия для лидов

### Неделя 4: Чат-бот
- [ ] Telegram-бот запущен
- [ ] FAQ настроены
- [ ] Web-чат на сайте

### Неделя 5-6: A/B тесты
- [ ] Инструмент A/B тестов
- [ ] 3 теста запущены
- [ ] Результаты анализируются

### Неделя 7-8: Партнерка
- [ ] Партнерская система
- [ ] Лендинг для партнеров
- [ ] Дашборд партнера
- [ ] Первые 10 партнеров

### Неделя 9-12: Контент
- [ ] Telegram-канал (500+ подписчиков)
- [ ] 10 статей в блоге
- [ ] YouTube-канал (5 видео)
- [ ] Email-база 1000+ лидов

---

**Результат:** Полностью автоматизированная система генерации дохода с минимальным участием человека! 🚀
