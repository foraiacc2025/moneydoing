# ✅ Чеклист деплоя MoneyDoing

## Перед запуском

### 1. Сервисы и аккаунты

- [ ] Зарегистрироваться на [ЮKassa](https://yookassa.ru/)
  - [ ] Получить `shop_id`
  - [ ] Получить `secret_key`
  - [ ] Настроить webhook URL
  
- [ ] Настроить Email (Gmail)
  - [ ] Включить 2FA
  - [ ] Создать App Password
  - [ ] Проверить отправку тестового письма

- [ ] Создать Telegram-бота
  - [ ] Получить токен через @BotFather
  - [ ] Узнать свой chat_id через @userinfobot

- [ ] Купить домен
  - [ ] Настроить DNS записи
  - [ ] Прописать A-запись на IP сервера

### 2. Сервер (VPS)

- [ ] Арендовать VPS (мин. 1GB RAM, Ubuntu 22.04)
  - Провайдеры: Selectel, Timeweb, FirstByte
  - Стоимость: от 300₽/месяц

- [ ] Подключиться к серверу через SSH
  ```bash
  ssh root@your-server-ip
  ```

- [ ] Обновить систему
  ```bash
  apt update && apt upgrade -y
  ```

### 3. Установка зависимостей на сервер

```bash
# Python 3.11
apt install -y python3.11 python3-pip

# Nginx
apt install -y nginx

# Git
apt install -y git

# Certbot (для SSL)
apt install -y certbot python3-certbot-nginx
```

### 4. Деплой приложения

```bash
# Клонировать репозиторий
cd /var/www
git clone https://github.com/your-repo/moneydoing.git
cd moneydoing

# Установить зависимости
pip3 install -e .

# Скопировать конфиг
cp .env.example .env
nano .env  # Заполнить все параметры

# Создать директории
mkdir -p data output static templates

# Проверить запуск
python3 -m app.main
```

### 5. Systemd сервис

```bash
nano /etc/systemd/system/moneydoing.service
```

Содержимое:
```ini
[Unit]
Description=MoneyDoing FastAPI App
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/var/www/moneydoing
Environment="PATH=/usr/local/bin:/usr/bin"
ExecStart=/usr/local/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000
Restart=always

[Install]
WantedBy=multi-user.target
```

```bash
# Запустить
systemctl enable moneydoing
systemctl start moneydoing
systemctl status moneydoing
```

### 6. Nginx

```bash
nano /etc/nginx/sites-available/moneydoing
```

Содержимое:
```nginx
server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

```bash
# Активировать
ln -s /etc/nginx/sites-available/moneydoing /etc/nginx/sites-enabled/
nginx -t
systemctl restart nginx
```

### 7. SSL сертификат

```bash
certbot --nginx -d yourdomain.com -d www.yourdomain.com
```

### 8. ЮKassa Webhook

В личном кабинете ЮKassa:
- URL: `https://yourdomain.com/webhook/yookassa`
- Метод: POST
- События: `payment.succeeded`, `payment.canceled`

### 9. Проверка работы

- [ ] Открыть https://yourdomain.com
- [ ] Создать тестовый заказ
- [ ] Проверить получение email
- [ ] Проверить Telegram-уведомление
- [ ] Проверить статистику на /dashboard

---

## После запуска

### Мониторинг

```bash
# Логи приложения
journalctl -u moneydoing -f

# Логи Nginx
tail -f /var/log/nginx/access.log
tail -f /var/log/nginx/error.log

# Использование ресурсов
htop
```

### Бэкапы

```bash
# Бэкап БД (каждый день в 03:00)
crontab -e

# Добавить:
0 3 * * * cp /var/www/moneydoing/data/store.db /var/backups/store-$(date +\%Y\%m\%d).db
```

### Обновления

```bash
cd /var/www/moneydoing
git pull
systemctl restart moneydoing
```

---

## Маркетинг

### Неделя 1: Запуск

- [ ] Настроить Яндекс.Метрику
  - [ ] Установить счетчик
  - [ ] Настроить цели
  
- [ ] Создать рекламные материалы
  - [ ] 5 баннеров разных размеров
  - [ ] 3 текста объявлений
  - [ ] Landing page A/B варианты

- [ ] Запустить первую кампанию
  - [ ] Яндекс.Директ: поиск (5,000₽)
  - [ ] VK Реклама: таргетинг (5,000₽)

### Неделя 2-4: Оптимизация

- [ ] Анализ конверсии
- [ ] A/B тестирование
- [ ] Масштабирование выигрышных кампаний
- [ ] Отключение нерентабельных

### Месяц 2-3: Рост

- [ ] Добавить новые продукты
- [ ] Запустить email-автоматизацию
- [ ] Создать партнерскую программу
- [ ] Запустить блог для SEO

---

## Финансы

### Стартовые затраты

| Статья | Сумма |
|--------|-------|
| Домен | 500₽/год |
| VPS | 300₽/мес |
| ЮKassa (комиссия) | 2.8% |
| Email (SendPulse) | Бесплатно до 15k писем |
| **Итого первый месяц** | ~1,000₽ |

### Рекламный бюджет

| Месяц | Бюджет | Ожидаемый доход | Прибыль |
|-------|--------|-----------------|---------|
| 1 | 10,000₽ | 150,000₽ | 140,000₽ |
| 2 | 30,000₽ | 400,000₽ | 370,000₽ |
| 3 | 100,000₽ | 1,000,000₽ | 900,000₽ |

---

## 🎯 Цель: 50,000₽/день

### Roadmap

**Месяц 1-2:** 5,000₽/день (150,000₽/мес)  
**Месяц 3-4:** 20,000₽/день (600,000₽/мес)  
**Месяц 5-6:** 50,000₽/день (1,500,000₽/мес) ✅

---

## 📞 Контакты поддержки

- Техподдержка: support@yourdomain.com
- Telegram: @your_support_bot
- Документация: https://yourdomain.com/docs

---

**Удачи в запуске! 🚀**
