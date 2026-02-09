"""
MoneyDoing — FastAPI-приложение
Основной сервер: лендинг, оплата, доставка, webhook, статистика
"""
import os
import uuid
from datetime import datetime, timezone, date
from pathlib import Path
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Depends, HTTPException
from fastapi.responses import HTMLResponse, FileResponse, RedirectResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from loguru import logger
from pydantic import BaseModel, EmailStr

from app.config import settings
from app.database import init_db, get_session, Order, DailyStats
from app.payments import payment_service
from app.delivery import send_product_email, notify_telegram


# === Lifespan ===
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Инициализация при старте"""
    os.makedirs("data", exist_ok=True)
    await init_db()
    logger.info("🚀 {} запущен на {}", settings.app_name, settings.app_url)
    yield
    logger.info("👋 Сервер остановлен")


# === Приложение ===
app = FastAPI(
    title=settings.app_name,
    description="Автоматизированный магазин цифровых продуктов",
    version="1.0.0",
    lifespan=lifespan,
)

# Статика и шаблоны
STATIC_DIR = Path(__file__).parent.parent / "static"
TEMPLATES_DIR = Path(__file__).parent.parent / "templates"
PRODUCT_DIR = Path(__file__).parent.parent / "output"

app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))


# === Модели запросов ===
class CreateOrderRequest(BaseModel):
    email: str  # EmailStr из pydantic


# === Middleware: счетчик посещений ===
@app.middleware("http")
async def track_visits(request: Request, call_next):
    if request.url.path == "/" and request.method == "GET":
        try:
            async for session in get_session():
                today = date.today().isoformat()
                stats = await session.get(DailyStats, today)
                if not stats:
                    stats = DailyStats(date=today, visits=0)
                    session.add(stats)
                stats.visits += 1
                await session.commit()
        except Exception:
            pass
    return await call_next(request)


# === Маршруты ===

@app.get("/", response_class=HTMLResponse)
async def landing_page(request: Request):
    """Главная страница — лендинг"""
    return templates.TemplateResponse("index.html", {
        "request": request,
        "product_name": settings.product_name,
        "product_price": settings.product_price,
        "app_name": settings.app_name,
    })


@app.post("/api/order")
async def create_order(
    data: CreateOrderRequest,
    request: Request,
    session: AsyncSession = Depends(get_session),
):
    """Создать заказ и перенаправить на оплату"""
    # Создаем заказ
    order = Order(
        email=data.email,
        amount=settings.product_price,
        currency=settings.product_currency,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent", ""),
    )
    session.add(order)
    await session.commit()

    # Создаем платеж
    payment = await payment_service.create_payment(order.id, data.email)
    order.payment_id = payment["payment_id"]
    await session.commit()

    # Обновляем дневную статистику
    today = date.today().isoformat()
    stats = await session.get(DailyStats, today)
    if not stats:
        stats = DailyStats(date=today)
        session.add(stats)
    stats.orders_created += 1
    await session.commit()

    logger.info("Заказ создан: {} -> {}", order.id[:8], data.email)

    return {"redirect_url": payment["confirmation_url"], "order_id": order.id}


@app.get("/success/{order_id}", response_class=HTMLResponse)
async def success_page(
    order_id: str,
    request: Request,
    session: AsyncSession = Depends(get_session),
):
    """Страница после успешной оплаты"""
    order = await session.get(Order, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Заказ не найден")

    # Проверяем оплату
    if order.payment_id and order.status == "pending":
        payment_info = await payment_service.check_payment(order.payment_id)
        if payment_info.get("paid") or payment_info.get("status") == "succeeded":
            order.status = "paid"
            order.paid_at = datetime.now(timezone.utc)
            await session.commit()

            # Обновляем статистику
            today = date.today().isoformat()
            stats = await session.get(DailyStats, today)
            if not stats:
                stats = DailyStats(date=today)
                session.add(stats)
            stats.orders_paid += 1
            stats.revenue += order.amount
            if stats.orders_created > 0:
                stats.conversion_rate = stats.orders_paid / stats.orders_created
            await session.commit()

            # Отправляем продукт
            download_url = f"{settings.app_url}/download/{order.download_token}"
            await send_product_email(order.email, download_url, order.id)

            # Уведомляем в Telegram
            await notify_telegram(
                f"💰 <b>Новая продажа!</b>\n"
                f"Сумма: {order.amount}₽\n"
                f"Email: {order.email}\n"
                f"Заказ: #{order.id[:8]}"
            )

            order.status = "delivered"
            order.delivered_at = datetime.now(timezone.utc)
            await session.commit()

            logger.info("✅ Заказ оплачен и доставлен: {}", order.id[:8])

    return templates.TemplateResponse("success.html", {
        "request": request,
        "order": order,
        "product_name": settings.product_name,
        "download_url": f"{settings.app_url}/download/{order.download_token}" if order.status == "delivered" else None,
    })


@app.get("/demo-payment/{order_id}")
async def demo_payment(order_id: str, session: AsyncSession = Depends(get_session)):
    """Демо-оплата (для тестирования без ЮKassa)"""
    order = await session.get(Order, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Заказ не найден")
    return RedirectResponse(url=f"/success/{order_id}")


@app.get("/download/{token}")
async def download_product(token: str, session: AsyncSession = Depends(get_session)):
    """Скачать оплаченный продукт"""
    result = await session.execute(
        select(Order).where(Order.download_token == token)
    )
    order = result.scalar_one_or_none()

    if not order:
        raise HTTPException(status_code=404, detail="Ссылка недействительна")

    if order.status not in ("paid", "delivered"):
        raise HTTPException(status_code=403, detail="Заказ не оплачен")

    # Ищем PDF файл
    pdf_path = PRODUCT_DIR / "prompt_bundle_pro.pdf"
    if not pdf_path.exists():
        # Fallback: отдаем markdown
        md_path = PRODUCT_DIR / "prompt_bundle_pro.md"
        if md_path.exists():
            order.downloaded = True
            await session.commit()
            return FileResponse(
                path=str(md_path),
                filename="PromptBundle_Pro_500_Prompts.md",
                media_type="text/markdown",
            )
        raise HTTPException(status_code=404, detail="Файл продукта не найден. Обратитесь в поддержку.")

    order.downloaded = True
    await session.commit()

    return FileResponse(
        path=str(pdf_path),
        filename="PromptBundle_Pro_500_Prompts.pdf",
        media_type="application/pdf",
    )


# === Webhook от ЮKassa ===
@app.post("/webhook/yookassa")
async def yookassa_webhook(request: Request, session: AsyncSession = Depends(get_session)):
    """
    Webhook от ЮKassa — подтверждение оплаты.
    Настройте URL: {APP_URL}/webhook/yookassa в личном кабинете ЮKassa.
    """
    body = await request.json()
    event = body.get("event")
    payment_obj = body.get("object", {})
    payment_id = payment_obj.get("id")

    logger.info("Webhook ЮKassa: event={}, payment_id={}", event, payment_id)

    if event == "payment.succeeded":
        result = await session.execute(
            select(Order).where(Order.payment_id == payment_id)
        )
        order = result.scalar_one_or_none()
        if order and order.status == "pending":
            order.status = "paid"
            order.paid_at = datetime.now(timezone.utc)
            await session.commit()

            # Доставка
            download_url = f"{settings.app_url}/download/{order.download_token}"
            await send_product_email(order.email, download_url, order.id)
            await notify_telegram(
                f"💰 <b>Оплата (webhook)!</b>\nСумма: {order.amount}₽\nEmail: {order.email}"
            )

            order.status = "delivered"
            order.delivered_at = datetime.now(timezone.utc)

            today = date.today().isoformat()
            stats = await session.get(DailyStats, today)
            if not stats:
                stats = DailyStats(date=today)
                session.add(stats)
            stats.orders_paid += 1
            stats.revenue += order.amount
            await session.commit()

    return {"status": "ok"}


# === API Статистики (для дашборда) ===
@app.get("/api/stats")
async def get_stats(session: AsyncSession = Depends(get_session)):
    """Получить статистику продаж"""
    today = date.today().isoformat()
    stats = await session.get(DailyStats, today)

    # Общая статистика
    total_revenue = await session.execute(
        select(func.sum(Order.amount)).where(Order.status.in_(["paid", "delivered"]))
    )
    total_orders = await session.execute(
        select(func.count(Order.id)).where(Order.status.in_(["paid", "delivered"]))
    )
    total_rev = total_revenue.scalar() or 0
    total_ord = total_orders.scalar() or 0

    # Последние 30 дней
    result = await session.execute(
        select(DailyStats).order_by(DailyStats.date.desc()).limit(30)
    )
    daily = result.scalars().all()

    return {
        "today": {
            "date": today,
            "visits": stats.visits if stats else 0,
            "orders": stats.orders_paid if stats else 0,
            "revenue": stats.revenue if stats else 0,
            "conversion": round(stats.conversion_rate * 100, 1) if stats else 0,
        },
        "total": {
            "revenue": total_rev,
            "orders": total_ord,
            "avg_check": round(total_rev / total_ord) if total_ord > 0 else 0,
        },
        "daily": [
            {
                "date": d.date,
                "visits": d.visits,
                "orders": d.orders_paid,
                "revenue": d.revenue,
            }
            for d in daily
        ],
    }


@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request):
    """Дашборд со статистикой"""
    return templates.TemplateResponse("dashboard.html", {"request": request})
