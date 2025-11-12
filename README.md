# Task Manager API

Приложение на Django REST Framework для создания, назначения, завершения и комментирования задач. Проект включает аутентификацию по JWT, автогенерируемую документацию API, автоматические тесты и Docker Compose для локальной разработки с PostgreSQL.

## Требования

- Python 3.13+
- [uv](https://docs.astral.sh/uv/) (уже входит в репозиторий)
- PostgreSQL 14+ (или используйте Docker Compose из проекта)

## Быстрый старт

```bash
uv sync
export DATABASE_URL=postgresql://postgres:postgres@localhost:5432/task_manager
python manage.py migrate
python manage.py createsuperuser  # опционально для доступа в админку
python manage.py runserver
```

Перейдите на `http://127.0.0.1:8000/api/docs/`, чтобы открыть интерактивный Swagger UI от `drf-spectacular`.

### Docker Compose

```bash
docker compose up --build
```

Команда запускает Django API (`http://localhost:8000`) и PostgreSQL (`localhost:5432`). Учётные данные совпадают с указанными выше.

### Создание пользователя

Для обращения к токен-эндпоинтам нужен активный пользователь. Создайте его локально через:

```bash
python manage.py createsuperuser
```

Если работаете через Docker Compose, выполните команду внутри сервиса API:

```bash
docker compose run --rm api python manage.py createsuperuser
```

Используйте эти же имя пользователя и пароль при вызове `POST /api/auth/token/`.

## Аутентификация

JWT-эндпоинты:

- `POST /api/auth/token/` — выдаёт access- и refresh-токены (нужно передать `username` и `password`).
- `POST /api/auth/token/refresh/` — обновляет access-токен.

Передавайте access-токен в запросах через заголовок `Authorization: Bearer <token>`. Для сессий доступен браузерный логин по адресу `/api/auth/login/`.

## Обзор API

| Маршрут | Описание |
| --- | --- |
| `GET/POST /api/tasks/` | Список или создание задач. Передайте `title`, опционально `description` и `assignee_id`.
| `GET/PATCH/DELETE /api/tasks/{id}/` | Получение, обновление или удаление задачи. Изменение `status` на `completed` помечает задачу выполненной.
| `POST /api/tasks/{id}/assign/` | Назначение или снятие исполнителя (`assignee_id` или `null`). При назначении статус переключается в `in_progress`.
| `POST /api/tasks/{id}/complete/` | Упрощённый способ отметить задачу выполненной.
| `GET/POST /api/comments/` | Список или создание комментариев. Есть фильтр `?task=<id>`. При создании требуются `task` и `body`.

Каждый ответ задачи содержит данные автора, исполнителя и связанных комментариев, чтобы клиенту не приходилось делать дополнительные запросы.

## Тесты

Запустите автоматические тесты API (по умолчанию используется SQLite, при желании переопределите `DATABASE_URL`):

```bash
DATABASE_URL=sqlite:///db.sqlite3 python manage.py test
```

## Переменные окружения

| Переменная | Назначение |
| --- | --- |
| `DATABASE_URL` | Строка подключения к базе. По умолчанию `postgresql://postgres:postgres@localhost:5432/task_manager`.
| `DJANGO_SECRET_KEY` | Секретный ключ для криптографии.
| `DJANGO_ALLOWED_HOSTS` | Список разрешённых хостов через запятую.

## Дополнительно

- Админка (`/admin/`) поддерживает редактирование комментариев прямо в карточке задачи.
- Схема API доступна по `/api/schema/` и подойдёт для генерации клиентов или интеграционных тестов.
