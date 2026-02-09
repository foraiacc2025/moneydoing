"""
Модели базы данных — заказы, платежи, статистика
"""
import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Integer, Float, DateTime, Boolean, Text
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase

from app.config import settings


class Base(DeclarativeBase):
    pass


class Order(Base):
    """Заказ = одна продажа продукта"""
    __tablename__ = "orders"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    email = Column(String, nullable=False, index=True)
    amount = Column(Integer, nullable=False)  # Сумма в рублях
    currency = Column(String, default="RUB")
    status = Column(String, default="pending")  # pending -> paid -> delivered / failed
    payment_id = Column(String, nullable=True)  # ID платежа в ЮKassa
    download_token = Column(String, default=lambda: str(uuid.uuid4()))
    downloaded = Column(Boolean, default=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    paid_at = Column(DateTime, nullable=True)
    delivered_at = Column(DateTime, nullable=True)
    ip_address = Column(String, nullable=True)
    user_agent = Column(String, nullable=True)
    utm_source = Column(String, nullable=True)
    utm_medium = Column(String, nullable=True)
    utm_campaign = Column(String, nullable=True)
    notes = Column(Text, nullable=True)


class DailyStats(Base):
    """Дневная статистика"""
    __tablename__ = "daily_stats"

    date = Column(String, primary_key=True)  # YYYY-MM-DD
    visits = Column(Integer, default=0)
    orders_created = Column(Integer, default=0)
    orders_paid = Column(Integer, default=0)
    revenue = Column(Integer, default=0)  # В рублях
    conversion_rate = Column(Float, default=0.0)


# Создание движка и сессий
engine = create_async_engine(settings.database_url, echo=False)
async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


async def init_db():
    """Создать все таблицы"""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def get_session() -> AsyncSession:
    async with async_session() as session:
        yield session
