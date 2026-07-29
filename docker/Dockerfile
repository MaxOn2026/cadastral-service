FROM python:3.14-slim

WORKDIR /app

# Установка uv
RUN pip install uv

# Копирование и установка зависимостей с кэшированием
COPY requirements.txt .
RUN uv pip install --system --no-cache -r requirements.txt

# Копирование кода
COPY . .

# Запуск приложения
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]