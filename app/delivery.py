"""
Доставка продукта — отправка email + уведомление в Telegram
"""
import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from loguru import logger
import httpx

from app.config import settings


async def send_product_email(email: str, download_url: str, order_id: str):
    """Отправить письмо с ссылкой на скачивание"""
    html = f"""
    <html>
    <body style="font-family: 'Segoe UI', Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px;">
        <div style="text-align: center; padding: 30px 0;">
            <h1 style="color: #1a1a2e; margin: 0;">🎉 Спасибо за покупку!</h1>
        </div>
        <div style="background: #f8f9fa; border-radius: 12px; padding: 30px; margin: 20px 0;">
            <h2 style="color: #16213e; margin-top: 0;">{settings.product_name}</h2>
            <p style="color: #555; line-height: 1.6;">
                Ваш заказ <strong>#{order_id[:8]}</strong> оплачен. 
                Нажмите кнопку ниже, чтобы скачать продукт:
            </p>
            <div style="text-align: center; margin: 30px 0;">
                <a href="{download_url}" 
                   style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                          color: white; padding: 16px 40px; text-decoration: none; 
                          border-radius: 8px; font-weight: bold; font-size: 16px;
                          display: inline-block;">
                    📥 Скачать промпты
                </a>
            </div>
            <p style="color: #888; font-size: 13px;">
                Ссылка действительна 7 дней. Если у вас возникнут проблемы, 
                ответьте на это письмо.
            </p>
        </div>
        <div style="text-align: center; color: #aaa; font-size: 12px; padding: 20px;">
            {settings.app_name} | Цифровые продукты для профессионалов
        </div>
    </body>
    </html>
    """

    msg = MIMEMultipart("alternative")
    msg["Subject"] = f"✅ Ваш заказ готов — {settings.product_name}"
    msg["From"] = settings.smtp_from
    msg["To"] = email
    msg.attach(MIMEText(html, "html"))

    if not settings.smtp_user or not settings.smtp_password:
        logger.warning("SMTP не настроен — письмо не отправлено ({})", email)
        logger.info("Download URL для {}: {}", email, download_url)
        return False

    try:
        context = ssl.create_default_context()
        with smtplib.SMTP(settings.smtp_host, settings.smtp_port) as server:
            server.starttls(context=context)
            server.login(settings.smtp_user, settings.smtp_password)
            server.sendmail(settings.smtp_user, email, msg.as_string())
        logger.info("Письмо отправлено: {}", email)
        return True
    except Exception as e:
        logger.error("Ошибка отправки письма: {}", e)
        return False


async def notify_telegram(message: str):
    """Отправить уведомление администратору в Telegram"""
    if not settings.telegram_bot_token or not settings.telegram_admin_chat_id:
        logger.debug("Telegram не настроен — уведомление пропущено")
        return

    url = f"https://api.telegram.org/bot{settings.telegram_bot_token}/sendMessage"
    try:
        async with httpx.AsyncClient() as client:
            await client.post(url, json={
                "chat_id": settings.telegram_admin_chat_id,
                "text": message,
                "parse_mode": "HTML",
            })
        logger.info("Telegram-уведомление отправлено")
    except Exception as e:
        logger.error("Ошибка Telegram: {}", e)
