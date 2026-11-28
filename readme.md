# TeamFinder (Вариант 2)

## Запуск через Docker Compose

1. Клонировать репозиторий и настроить окружение:
   ```bash
   git clone https://github.com/maxbond3/team-finder-ad.git
   cd team-finder-ad
   cp .env_example .env
   ```

2. Собрать и поднять контейнеры:
   ```bash
   docker compose up --build -d
   ```

3. Выполнить инициализацию в контейнере `web`:
   ```bash
   docker compose exec web python manage.py migrate
   docker compose exec web python manage.py collectstatic
   docker compose exec web python manage.py loaddata fixtures/initial_data.json
   docker compose restart web
   ```

Проект будет доступен по адресу `http://localhost:8000` (админка — `/admin/`).

## Тестовые аккаунты (из фикстуры)

- **Администратор:** `admin@mail.ru` / `admin`
- **Иван Иванов:** `ivan.ivanov@mail.ru` / `ivanov`
- **Сергей Волков:** `sergei.volkov@mail.ru` / `sergei`
