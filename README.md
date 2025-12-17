# FastAPI Microservices Project

Проект содержит два независимых микросервиса, реализованных на **FastAPI** и упакованных в **Docker-контейнеры**.  
Данные каждого сервиса хранятся в **SQLite** и сохраняются между перезапусками контейнеров с помощью **именованных Docker-томов**.

---

## Состав проекта

### 1. ToDo Service
Сервис для управления списком задач с поддержкой CRUD-операций.

**Функциональность:**
- создание задач
- получение списка задач
- получение задачи по ID
- обновление задачи
- удаление задачи

**Хранилище:** SQLite  
**Документация:** `/docs`

---

### 2. Short URL Service
Сервис для сокращения URL и перенаправления по короткому идентификатору.

**Функциональность:**
- создание короткой ссылки
- редирект по короткому идентификатору
- получение информации о ссылке (оригинальный URL, дата создания, количество переходов)

**Хранилище:** SQLite  
**Документация:** `/docs`

---

## Структура репозитория

```
my-fastapi-project/
├── docker-compose.yml
├── README.md
├── .gitignore
├── todo_app/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── main.py
│   └── .dockerignore
└── shorturl_app/
    ├── Dockerfile
    ├── requirements.txt
    ├── main.py
    └── .dockerignore
```

---

## Используемые технологии

- Python 3.12
- FastAPI
- Uvicorn
- SQLite
- Docker / Docker Compose

---

## Запуск через Docker Compose (рекомендуется)

```bash
docker compose up -d --build
```

После запуска сервисы будут доступны:

- **ToDo Service:** http://localhost:8000/docs  
- **Short URL Service:** http://localhost:8001/docs  

Остановка сервисов:
```bash
docker compose down
```

---

## Запуск сервисов отдельно через Docker

### Создание именованных томов
```bash
docker volume create todo_data
docker volume create shorturl_data
```

### ToDo Service
```bash
docker run -d -p 8000:80 -v todo_data:/app/data <DOCKER_HUB_LOGIN>/todo-service:latest
```

### Short URL Service
```bash
docker run -d -p 8001:80 -v shorturl_data:/app/data <DOCKER_HUB_LOGIN>/shorturl-service:latest
```

---

## API эндпоинты

### ToDo Service
- `POST /items`
- `GET /items`
- `GET /items/{item_id}`
- `PUT /items/{item_id}`
- `DELETE /items/{item_id}`

### Short URL Service
- `POST /shorten`
- `GET /{short_id}`
- `GET /stats/{short_id}`

---

## Хранение данных

- SQLite-файлы располагаются в директории `/app/data`
- Директория подключается как Docker volume
- Данные сохраняются после перезапуска контейнеров

---

## Публикация образов в Docker Hub

```bash
docker build -t <DOCKER_HUB_LOGIN>/todo-service:latest ./todo_app
docker build -t <DOCKER_HUB_LOGIN>/shorturl-service:latest ./shorturl_app

docker push <DOCKER_HUB_LOGIN>/todo-service:latest
docker push <DOCKER_HUB_LOGIN>/shorturl-service:latest
```

---


Учебный проект по FastAPI, Docker и микросервисной архитектуре.