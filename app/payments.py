"""
Платежная система — интеграция с ЮKassa
Документация: https://yookassa.ru/developers/api
"""
import uuid
from datetime import datetime, timezone
from loguru import logger

from app.config import settings


class PaymentService:
    """Работа с платежами через ЮKassa"""

    def __init__(self):
        self._configured = False
        if settings.yookassa_shop_id and settings.yookassa_secret_key:
            try:
                from yookassa import Configuration
                Configuration.account_id = settings.yookassa_shop_id
                Configuration.secret_key = settings.yookassa_secret_key
                self._configured = True
                logger.info("ЮKassa настроена: shop_id={}", settings.yookassa_shop_id)
            except Exception as e:
                logger.warning("ЮKassa не настроена: {}", e)

    @property
    def is_configured(self) -> bool:
        return self._configured

    async def create_payment(self, order_id: str, email: str) -> dict:
        """
        Создать платеж в ЮKassa.
        Возвращает URL для перенаправления пользователя.
        """
        if not self._configured:
            # Демо-режим: возвращаем фейковый URL
            logger.warning("ЮKassa не настроена — демо-режим")
            return {
                "payment_id": f"demo_{uuid.uuid4().hex[:12]}",
                "confirmation_url": f"{settings.app_url}/demo-payment/{order_id}",
                "status": "demo",
            }

        from yookassa import Payment

        payment = Payment.create({
            "amount": {
                "value": f"{settings.product_price}.00",
                "currency": settings.product_currency,
            },
            "confirmation": {
                "type": "redirect",
                "return_url": f"{settings.app_url}/success/{order_id}",
            },
            "capture": True,
            "description": settings.product_name,
            "metadata": {
                "order_id": order_id,
                "email": email,
            },
            "receipt": {
                "customer": {"email": email},
                "items": [{
                    "description": settings.product_name,
                    "quantity": "1",
                    "amount": {
                        "value": f"{settings.product_price}.00",
                        "currency": settings.product_currency,
                    },
                    "vat_code": 1,  # Без НДС
                    "payment_mode": "full_payment",
                    "payment_subject": "intellectual_activity",
                }],
            },
        }, uuid.uuid4().hex)

        logger.info("Платеж создан: {} -> {}", order_id, payment.id)

        return {
            "payment_id": payment.id,
            "confirmation_url": payment.confirmation.confirmation_url,
            "status": payment.status,
        }

    async def check_payment(self, payment_id: str) -> dict:
        """Проверить статус платежа"""
        if not self._configured or payment_id.startswith("demo_"):
            return {"status": "succeeded", "paid": True}

        from yookassa import Payment
        payment = Payment.find_one(payment_id)

        return {
            "status": payment.status,
            "paid": payment.paid,
        }


# Синглтон
payment_service = PaymentService()
