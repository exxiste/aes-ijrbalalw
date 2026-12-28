# Веб-приложение «Чат-бот поддержки»

Итоговый проект по курсу «Разработка программных модулей. Продвинутый Python».

## Установка и запуск

1. Создайте и активируйте виртуальное окружение:
   ```bash
   python -m venv venv
   source venv/bin/activate  # Для Windows: venv\Scripts\activate
   ```

2. Установите зависимости:
   ```bash
   pip install -r requirements.txt
   ```

3. Примените миграции базы данных:
   ```bash
   alembic revision --autogenerate -m "Initial migration"
   alembic upgrade head
   ```

4. Запустите сервер:
   ```bash
   uvicorn app.main:app --reload
   ```

5. Откройте интерактивную документацию Swagger UI в браузере:
   `http://127.0.0`

## Запуск тестов

```bash
pytest -v
```
