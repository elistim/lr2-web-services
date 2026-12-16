# ЛР № 2. Разработка веб-сервиса

Вариант 9 «Услуги парикмахерских».

[Прайс-лист](https://lr2-web-services.onrender.com/) · [Swagger](https://lr2-web-services.onrender.com/docs/) · [Верификация](https://lr2-web-services.onrender.com/verify)

На Flask разработан веб-сервис для ведения прайс-листа парикмахерской. Реализованы добавление, изменение и удаление услуг, а также сортировка по любому полю.

Для проверки добавлено пять услуг. На вкладке «Статистика» приведены результаты расчётов по числовым полям. Для исходного списка средняя цена составляет 1700 ₽, минимальная – 900 ₽, максимальная – 3200 ₽.

Для каждого сеанса создаётся отдельная копия прайс-листа. После перезапуска сервера или удаления cookie восстанавливается исходный список.

## Запуск в PowerShell

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

Локальный адрес – http://127.0.0.1:5000/

## API

| Запрос | Назначение |
| --- | --- |
| `GET /api/services?sort=price&order=asc` | Вывод списка услуг по возрастанию цены |
| `GET /api/services/1` | Получение данных об услуге № 1 |
| `POST /api/services` | Добавление услуги |
| `PUT /api/services/1` | Изменение данных об услуге № 1 |
| `DELETE /api/services/1` | Удаление услуги № 1 |
| `GET /api/stats` | Расчёт минимума, среднего и максимума по каждому числовому полю |

Параметр `sort` задаёт поле сортировки, `order` – направление (`asc` или `desc`).

Пример для `POST` и `PUT` в Swagger (`/docs/`)

```json
{"name":"Полировка волос","category":"Уход","price":1500,"minutes":45,"discount":10}
```

Цена указана в рублях до скидки, время – в минутах, скидка – в процентах.

## Примеры из главы 3

Примеры из методического пособия вынесены в файл `examples.py`. В разделе 3.1 использована библиотека [Flasgger](https://lr2-web-services.onrender.com/apidocs/), в разделе 3.2 – [Flask-RESTX](https://lr2-web-services.onrender.com/docs/).

В запросе `POST /list/` переданы данные `{"len":"3","array":["11","5","3"]}`. В ответ на `GET /list/minmax` получено `{"min":3.0,"max":11.0}`.

## Верификация

На странице `/verify` выводятся дата сервера и токен из переменной `VERIFY_TOKEN`. В заголовке `X-Verify-Hash` передаётся хеш нормализованного HTML-кода страницы (SHA-256).

```powershell
curl.exe -i https://lr2-web-services.onrender.com/verify
```

## Тесты

```powershell
.\.venv\Scripts\python.exe -m pip install pytest==8.4.2
.\.venv\Scripts\python.exe -m pytest -q
```

## Запуск на Render

Сборка – `pip install -r requirements.txt`

Запуск – `gunicorn --workers 1 --bind 0.0.0.0:$PORT app:app`

Для Gunicorn задан один рабочий процесс, так как прайс-листы хранятся в памяти приложения.
