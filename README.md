# Аналитическая платформа для маркетплейса

Учебный аналитический проект, имитирующий аналитическую платформу
маркетплейса.

Цель проекта: пройти полный путь от генерации и загрузки данных до построения
аналитических витрин и визуализации данных при помощт Apache Superset.

## Архитектура

```text
                Synthetic Data
                   Generation
                       │
                       ▼
                      CSV
                       │
                       ▼
                  ┌─────────┐
                  │ Staging │
                  └────┬────┘
                       │
                       ▼
                  ┌─────────┐
                  │   DWH   │
                  └────┬────┘
                       │
                       ▼
                   Data Marts
                       │
                       ▼
                 Apache Superset
                       │
                       ▼
                  Dashboards
```

Все поднимается при помощи docker compose

```text
    Docker Compose и сервисы
    │
    ├── ClickHouse
    │   └── DWH / Staging / Витрины данных
    │
    ├── PostgreSQL
    │   └── Метаданные для Superset
    ├── Redis
    │   └── Кэш Superset
    │
    ├── Apache Superset
    │   └── BI
    │
    └── Loader
        └── Загрузчик данных в ClickHouse
```

## Стек технологий:

- Python - генерация и загрузка синтетических данных

- Faker - генерация тестовых данных

- Pydantic - модели и валидация генерируемых данных

- ClickHouse - аналитическое хранилище данных

- Apache Superset - BI

- PostgreSQL - метеданные для Superset

- Redis - кэш для Superset

- Docker/Docker Compose - контейнеризация проекта

- Git - контроль версий

## Задачи проекта:

- Спроектировать модель данных маркетплейса;

- Разработать генератор связанных синтетических данных;

- Организовать загрузку данных в ClickHouse;

- Разделить данные на staging (при загрузке) и DWH;

- Спроектировать аналитические витрины;

- "Подружить" ClickHouse к Apache Superset;

- Построить дашборды для анализа маркетплейса.

Проект также используется для практики проектирования таблиц ClickHouse, 
выбора ORDER BY, работы с движками семейства MergeTree, 
типами данных и построения аналитических запросов

## Основные сущности

```text
    User
    │
    ├─────────────── Seller
    │                   │
    │                   └──────── ProductListing
    │                              │
    │                              └──────── Product
    │
    └─────────────── Order
                        │
                        └──────── SellerOrder
                                    │
                                    └──────── OrderItem
                                            │
                                            └──────── ProductListing
```

## Структура проекта

```text
    .
    ├── clickhouse/
    │    ├── config.d/
    │    ├── init/
    │    └── user.d/
    │        └── users.xml
    ├── generator/
    │    ├── src/
    │    │   ├── models.py
    │    │   ├── generate_product.py
    │    │   ├── generate_seller.py
    │    │   └── и другие генераторы
    │    └── Dockerfile
    ├── loader/
    │    ├── loader_config.py
    │    └── loader.py
    ├── superset/
    |    ├── superset_config.py
    │    └── Dockerfile
    ├── assets/
    |    └── dashboards/
    ├── docker-compose.yml
    ├── init_db.sql
    ├── .env.example
    └── README.md
```

## Запуск проекта

Клонирование репозитория
```bash
    git clone https://github.com/Front3ndy/clickhouse_superset_data_mart.git && cd clickhouse_superset_data_mart
```

Создание .env на основе примера
```bash
    cp .env.example .env
```

Запуск контейнеров
```bash
    docker compose up --build -d
```

## PS

В директории assets/dashboards есть архивы с дашбордами
По желанию через интерфейс Superset (localhost:8123) можно импортировать их, ознакомиться