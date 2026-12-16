# ЛР № 2. Разработка веб-сервиса

Вариант 9 «Услуги парикмахерских».

[Прайс-лист](https://lr2-web-services.onrender.com/) · [Swagger](https://lr2-web-services.onrender.com/docs/) · [Верификация](https://lr2-web-services.onrender.com/verify)

В прайс-листе можно добавлять, изменять и удалять услуги. Нажатие на заголовок столбца сортирует таблицу, повторное нажатие меняет порядок.

Для проверки я добавил пять услуг. На вкладке «Статистика» для них получается средняя цена 1700 ₽, минимальная – 900 ₽, максимальная – 3200 ₽.

У каждого посетителя своя копия прайс-листа. После перезапуска сервера или удаления cookie список возвращается к исходному виду.

## Запуск в PowerShell

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

Локальный адрес – http://127.0.0.1:5000/

## API

| Запрос | Что делает |
| --- | --- |
| `GET /api/services?sort=price&order=asc` | Выводит услуги по возрастанию цены |
| `GET /api/services/1` | Возвращает услугу № 1 |
| `POST /api/services` | Добавляет услугу и присваивает ей номер |
| `PUT /api/services/1` | Обновляет все поля услуги № 1 |
| `DELETE /api/services/1` | Удаляет услугу № 1 |
| `GET /api/stats` | Возвращает статистику по прайс-листу |

В `sort` можно указать любое поле, в `order` – `asc` или `desc`.

Пример для `POST` и `PUT` в Swagger (`/docs/`)

```json
{"name":"Полировка волос","category":"Уход","price":1500,"minutes":45,"discount":10}
```

Цена указана в рублях до скидки, время – в минутах, скидка – в процентах.

## Примеры из главы 3

Примеры из методички вынес в `examples.py`. В разделе 3.1 использовал [Flasgger](https://lr2-web-services.onrender.com/apidocs/), в разделе 3.2 – [Flask-RESTX](https://lr2-web-services.onrender.com/docs/).

Например, если отправить `{"len":"3","array":["11","5","3"]}` через `POST /list/`, то `GET /list/minmax` вернёт `{"min":3.0,"max":11.0}`.

## Верификация

На `/verify` видны дата сервера и токен из `VERIFY_TOKEN`. В заголовке `X-Verify-Hash` – SHA-256 нормализованного HTML.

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

Один процесс нужен, потому что прайс-листы хранятся в памяти приложения.
