# Пробор

Лабораторная работа № 2 «Разработка веб-сервиса», вариант 9 «Услуги парикмахерских». Учебные цены указаны в рублях до скидки, время в минутах, скидка в процентах.

## Локальный запуск

В Windows откройте PowerShell в каталоге с файлом app.py.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

Откройте http://127.0.0.1:5000/ . Щелчок по заголовку столбца меняет сортировку. Нажмите «Добавить услугу», чтобы создать запись. Карандаш открывает форму изменения, корзина запрашивает подтверждение удаления. Вкладка «Статистика» показывает минимум, среднее и максимум для каждого числового поля. При пустом списке API возвращает null, интерфейс показывает прочерк.

## API

- Swagger UI на /docs/ и спецификация /swagger.json.
- GET /api/services?sort=price&order=asc возвращает список. Допустимы id, name, category, price, minutes, discount и направления asc, desc.
- GET /api/services/1 возвращает запись № 1. GET /api/stats возвращает сводку.
- POST /api/services принимает все пять полей без id. PUT /api/services/6 заменяет запись целиком. DELETE /api/services/6 удаляет её.

В Swagger раскройте метод, нажмите Try it out, затем Execute. Для POST и PUT можно использовать этот объект.

```json
{"name":"Полировка волос","category":"Уход","price":1500,"minutes":45,"discount":10}
```

Ответ на POST содержит новый id. В чистом сеансе это 6. Укажите его в адресе для чтения, изменения и удаления. Попытка повторного удаления вернёт 404. Для команды curl сохраняйте cookie между запросами, например:

```powershell
curl.exe -c session.txt "http://127.0.0.1:5000/api/services?sort=price"
curl.exe -b session.txt http://127.0.0.1:5000/api/stats
```

Данные учебные. Каталог хранится в памяти одного процесса. У каждого браузера отдельная копия по cookie. При очистке cookie, перезапуске сервера или вытеснении из кэша восстанавливаются пять начальных записей. Кэш рассчитан на 256 сеансов, каждый каталог на 200 записей. Не вводите персональные данные.

## Примеры главы 3

В examples.py раздел 3.1 выполнен с Flasgger. Откройте /apidocs/, /info/all/ и /sitepart/colors/rgb/. В разделе 3.2 используется Flask-RESTX, совместимое продолжение Flask-RESTPlus. В /docs/ доступны /main/, /part/, /part/1111, /list/, /list/minmax и /list/makerand?len=7&minval=1&maxval=12. Пример /templ/ возвращает строку template. В POST /list/ передайте {"len":"3","array":["11","5","3"]}. Затем GET /list/minmax вернёт минимум 3 и максимум 11.

## Проверка и запуск на Render

```powershell
.\.venv\Scripts\python.exe -m pip install pytest==8.4.2
.\.venv\Scripts\python.exe -m pytest -q
```

GitHub Actions запускает те же тесты при push и pull request. Для публикации используется Web Service на Python 3.13, команда сборки `pip install -r requirements.txt`, запуск `gunicorn --workers 1 --bind 0.0.0.0:$PORT app:app`. Путь проверки состояния – `/`. Переменную PORT предоставляет Render. Внешняя СУБД и файл .env для запуска не нужны.
