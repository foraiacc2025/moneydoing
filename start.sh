#!/usr/bin/env bash
# Скрипт быстрого запуска MoneyDoing

set -e

echo "🚀 MoneyDoing — Быстрый запуск"
echo ""

# Проверка Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 не найден. Установите Python 3.11+"
    exit 1
fi

echo "✓ Python найден: $(python3 --version)"

# Установка зависимостей
echo ""
echo "📦 Установка зависимостей..."
pip install -e . --quiet || {
    echo "❌ Ошибка установки зависимостей"
    exit 1
}

echo "✓ Зависимости установлены"

# Проверка .env
if [ ! -f .env ]; then
    echo ""
    echo "⚙️  Создание .env файла..."
    cp .env.example .env
    echo "✓ .env создан (настройте его перед продакшеном!)"
fi

# Создание директорий
echo ""
echo "📁 Создание необходимых директорий..."
mkdir -p data output static templates

# Проверка продукта
if [ ! -f output/prompt_bundle_pro.md ]; then
    echo "⚠️  Файл продукта не найден в output/"
    echo "   Добавьте ваш цифровой продукт в output/"
fi

echo ""
echo "✅ Подготовка завершена!"
echo ""
echo "🎯 Запуск сервера..."
echo "   URL: http://localhost:8000"
echo "   Dashboard: http://localhost:8000/dashboard"
echo "   Остановка: Ctrl+C"
echo ""

# Запуск
exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
