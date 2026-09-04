FROM python:3.12-slim

WORKDIR /app

# Установка uv
RUN curl -LsSf https://astral.sh/uv/install.sh | sh
ENV PATH="/root/.local/bin:$PATH"

# Копирование и установка зависимостей с кэшированием
COPY requirements.txt .
RUN uv pip install --system --no-cache -r requirements.txt

# Копирование кода
COPY . .

# Запуск приложения
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
