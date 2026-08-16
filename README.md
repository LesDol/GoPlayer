# GoPlayer — Каталог музыкальных альбомов

Веб-приложение для каталогизации музыкальных альбомов: исполнители, альбомы, песни (одна песня может входить в разные альбомы с разными порядковыми номерами).

**Стек:** Django REST Framework (backend) + Vue 3 / Quasar (frontend).

## Быстрый старт (Docker)

```bash
docker compose up --build -d
```

После запуска:
- Фронтенд: http://localhost:3000
- Backend (главная): http://localhost:8000
- API (интерактивный): http://localhost:8000/api/
- Документация API: http://localhost:8000/api/docs/
- Админка: http://localhost:8000/admin/ (также через http://localhost:3000/admin/)

**Доступ в админку:** логин `admin`, пароль `admin`

Миграции и демо-данные применяются автоматически при старте контейнера.

Остановка:

```bash
docker compose down
```

## Локальный запуск (без Docker)

### Backend

По умолчанию используется **SQLite** — PostgreSQL не нужен.

**Windows (рекомендуется):**

```powershell
cd backend
.\local_start.ps1
```

**Или вручную:**

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # Linux/macOS
pip install -r requirements.txt
python manage.py migrate
python manage.py load_sample_library
python manage.py runserver 0.0.0.0:8000
```

API будет доступен на http://localhost:8000/api/

> Для локального PostgreSQL установите `USE_POSTGRES=1` и запустите БД на `localhost:5432`.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Фронтенд: http://localhost:5173 (запросы к API проксируются на backend).

## Структура данных

| Сущность | Поля |
|----------|------|
| **Исполнитель** | Имя |
| **Альбом** | Название, Исполнитель, Год выпуска |
| **Песня** | Название, Порядковый номер в альбоме |

## API (основные эндпоинты)

- `GET/POST /api/artists/`
- `GET/PUT/DELETE /api/artists/{id}/`
- `GET/POST /api/albums/`
- `GET/PUT/DELETE /api/albums/{id}/`
- `GET/POST /api/songs/`
- `POST /api/songs/upload/` — загрузка аудиофайла
- `GET /api/home/` — данные для главной страницы

## Демо-данные

```bash
python manage.py load_sample_library   # полная библиотека с демо-аудио
python manage.py load_demo_audio       # минимальный набор (fallback)
```

## Переменные окружения

| Переменная | Описание | По умолчанию |
|------------|----------|--------------|
| `USE_SQLITE` | Принудительно использовать SQLite | авто (SQLite локально) |
| `USE_POSTGRES` | Принудительно использовать PostgreSQL | `0` |
| `POSTGRES_HOST` | Хост PostgreSQL (`db` в Docker) | `localhost` |
| `DJANGO_DEBUG` | Режим отладки | `True` |
| `DJANGO_ADMIN_USER` | Логин админки | `admin` |
| `DJANGO_ADMIN_PASSWORD` | Пароль админки | `admin` |
| `VITE_API_URL` | URL API для фронтенда | `/api` (Docker), прокси в dev |
