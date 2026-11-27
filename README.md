# Блогикум. Часть 3

Учебный Django-проект шестого спринта. В проекте есть регистрации и профили,
публикации с изображениями и отложенной датой, комментарии, пагинация,
страницы ошибок и файловый бэкенд для писем.

## Локальный запуск

Из корня проекта в активированном окружении Python 3.12 выполните:

```bash
python -m pip install -r requirements.txt
python blogicum/manage.py migrate
python blogicum/manage.py runserver
```

Приложение открывается по адресу http://127.0.0.1:8000/.
Фикстуры из `db.json` можно загрузить командой
`python blogicum/manage.py loaddata db.json`. Категории добавляются в админке.
Файлы изображений и тестовые письма сохраняются в каталогах `blogicum/media/`
и `blogicum/sent_emails/`.

## Проверка

```bash
python -m pytest
python blogicum/manage.py makemigrations --check --dry-run
```

Приложение продолжает вторую часть «Блогикума». Для проверки использованы
учебные шаблоны и тесты из открытой копии материалов
<https://github.com/kretova-diana/django_sprint4-main/tree/576896e>.
