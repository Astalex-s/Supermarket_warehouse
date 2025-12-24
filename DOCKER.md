# 🐳 Docker инструкция

Инструкция по сборке и запуску приложения в Docker контейнере.

## Предварительные требования

- Установленный [Docker](https://www.docker.com/get-started)
- Docker должен быть запущен

## Быстрый старт

### Вариант 1: Использование Docker Compose (рекомендуется) ⭐

Самый простой способ запуска приложения:

```bash
docker-compose up -d
```

Эта команда автоматически:
- Соберет образ (если нужно)
- Запустит контейнер
- Настроит volumes для сохранения данных
- Настроит healthcheck

Приложение будет доступно по адресу:
```
http://localhost:5000
```

Для остановки:
```bash
docker-compose down
```

Подробнее о Docker Compose см. раздел ниже.

---

### Вариант 2: Использование Docker напрямую

#### 1. Сборка образа

Выполните команду в корневой директории проекта:

```bash
docker build -t supermarket-app:latest .
```

Эта команда:
- Создаст Docker образ с именем `supermarket-app` и тегом `latest`
- Установит все зависимости из `requirements.txt`
- Скопирует все файлы приложения в образ

#### 2. Запуск контейнера

После успешной сборки запустите контейнер:

```bash
docker run -d -p 5000:5000 --name supermarket-app supermarket-app:latest
```

Параметры:
- `-d` - запуск в фоновом режиме (detached)
- `-p 5000:5000` - проброс порта (хост:контейнер)
- `--name supermarket-app` - имя контейнера
- `supermarket-app:latest` - имя и тег образа

#### 3. Доступ к приложению

Приложение будет доступно по адресу:
```
http://localhost:5000
```

## Полезные команды

### Просмотр запущенных контейнеров
```bash
docker ps
```

### Просмотр всех контейнеров (включая остановленные)
```bash
docker ps -a
```

### Просмотр логов контейнера
```bash
docker logs supermarket-app
```

### Просмотр логов в реальном времени
```bash
docker logs -f supermarket-app
```

### Остановка контейнера
```bash
docker stop supermarket-app
```

### Запуск остановленного контейнера
```bash
docker start supermarket-app
```

### Перезапуск контейнера
```bash
docker restart supermarket-app
```

### Удаление контейнера
```bash
docker stop supermarket-app
docker rm supermarket-app
```

### Просмотр образов
```bash
docker images
```

### Удаление образа
```bash
docker rmi supermarket-app:latest
```

### Очистка системы (удаление неиспользуемых образов и контейнеров)
```bash
docker system prune -a
```

## Добавление тестовых данных

После запуска контейнера можно добавить тестовые данные:

```bash
docker exec -it supermarket-app python seed_data.py --clear
```

Или одной командой:

```bash
docker exec -it supermarket-app python seed_data.py
```

## Сохранение данных

По умолчанию база данных создается внутри контейнера и будет потеряна при его удалении. Для сохранения данных между перезапусками используйте volumes:

```bash
docker run -d -p 5000:5000 \
  -v $(pwd)/instance:/app/instance \
  --name supermarket-app \
  supermarket-app:latest
```

На Windows PowerShell:
```powershell
docker run -d -p 5000:5000 `
  -v ${PWD}/instance:/app/instance `
  --name supermarket-app `
  supermarket-app:latest
```

## Пересборка образа

Если вы внесли изменения в код, пересоберите образ:

```bash
docker build -t supermarket-app:latest .
docker stop supermarket-app
docker rm supermarket-app
docker run -d -p 5000:5000 --name supermarket-app supermarket-app:latest
```

Или с очисткой кэша:

```bash
docker build --no-cache -t supermarket-app:latest .
```

## Использование Docker Compose (рекомендуется)

В проекте уже есть файл `docker-compose.yml` для удобного управления контейнером.

### Запуск приложения

```bash
docker-compose up -d
```

Эта команда:
- Соберет образ (если еще не собран)
- Создаст и запустит контейнер в фоновом режиме
- Настроит volumes для сохранения данных
- Настроит healthcheck для проверки работоспособности

### Просмотр логов

```bash
docker-compose logs -f
```

### Остановка приложения

```bash
docker-compose down
```

### Перезапуск приложения

```bash
docker-compose restart
```

### Пересборка и запуск

Если вы внесли изменения в код:

```bash
docker-compose up -d --build
```

### Просмотр статуса

```bash
docker-compose ps
```

### Добавление тестовых данных через Docker Compose

```bash
docker-compose exec supermarket python seed_data.py --clear
```

### Преимущества Docker Compose

- Автоматическая настройка volumes для сохранения данных
- Упрощенное управление контейнером
- Healthcheck для мониторинга состояния
- Автоматический перезапуск при сбоях
- Легкое масштабирование (при необходимости)

## Troubleshooting

### Порт уже занят

Если порт 5000 уже занят, используйте другой порт:

```bash
docker run -d -p 8080:5000 --name supermarket-app supermarket-app:latest
```

Тогда приложение будет доступно на `http://localhost:8080`

### Контейнер не запускается

Проверьте логи:
```bash
docker logs supermarket-app
```

### Ошибка при сборке

Убедитесь, что:
- Docker запущен
- Вы находитесь в корневой директории проекта
- Файл `requirements.txt` существует
- Все файлы приложения на месте

### База данных не создается

База данных создается автоматически при первом запуске приложения. Если возникли проблемы, проверьте права доступа к директории `instance/`.

## Структура Dockerfile

- **FROM python:3.11-slim** - базовый образ Python
- **WORKDIR /app** - рабочая директория
- **ENV** - переменные окружения
- **RUN apt-get** - установка системных зависимостей
- **COPY requirements.txt** - копирование файла зависимостей
- **RUN pip install** - установка Python пакетов
- **COPY . .** - копирование всех файлов приложения
- **EXPOSE 5000** - открытие порта
- **CMD** - команда запуска приложения

## Дополнительная информация

- Приложение запускается в режиме отладки (`debug=True`)
- База данных SQLite сохраняется в директории `instance/`
- Все логи выводятся в консоль контейнера

