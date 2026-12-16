"""Вариант 9. Прайс-лист парикмахерской."""
from functools import lru_cache
from itertools import count
from secrets import token_hex
from statistics import mean

from flask import Flask, render_template, request, session
from flask_restx import Api, Resource, abort, fields
from examples import register

app = Flask(__name__)
app.config.update(SECRET_KEY=token_hex(), MAX_CONTENT_LENGTH=16384,
                  SESSION_COOKIE_SAMESITE="Lax", RESTX_MASK_SWAGGER=False,
                  RESTX_JSON={"ensure_ascii": False},
                  RESTX_ERROR_404_HELP=False, SWAGGER_UI_DOC_EXPANSION="list")


@app.get("/")
def home():
    return render_template("index.html")


api = Api(app, title="Услуги парикмахерских", version="1.0",
          doc="/docs/", description="Данные хранятся в пределах сеанса.")
ns = api.namespace("api", description="Прайс-лист")
schema = api.model("ServiceInput", {
    "name": fields.String(required=True, min_length=1, max_length=60,
                          example="Полировка волос"),
    "category": fields.String(required=True, min_length=1,
                              max_length=30, example="Уход"),
    "price": fields.Integer(required=True, min=1, max=100000, example=1500),
    "minutes": fields.Integer(required=True, min=1, max=480, example=45),
    "discount": fields.Integer(required=True, min=0, max=100, example=10)
}, strict=True)
row = api.model("Service", {"id": fields.Integer, **schema})
numeric = ("id", "price", "minutes", "discount")
columns = ["id", *schema]
sample = [
    ("Женская стрижка", "Стрижки", 1800, 60, 10),
    ("Мужская стрижка", "Стрижки", 1200, 30, 0),
    ("Укладка феном", "Укладки", 1400, 40, 5),
    ("Окрашивание корней", "Окрашивание", 3200, 90, 15),
    ("Уход за волосами", "Уход", 900, 30, 0)
]


# У каждого посетителя свой набор данных. Кэш ограничен.
@lru_cache(maxsize=256)
def catalog(key):
    records = {i: dict(zip(columns, (i, *values)))
               for i, values in enumerate(sample, 1)}
    return records, count(len(records) + 1)


def data():
    return catalog(session.setdefault("key", token_hex(16)))


def read_body():
    item = request.get_json()
    for key in ("name", "category"):
        item[key] = item[key].strip()
        if not item[key]:
            abort(400, "Заполните поле " + key)
    for key in numeric[1:]:
        if type(item[key]) is not int:
            abort(400, "Нужно целое число в поле " + key)
    return item


@ns.route("/services")
class Services(Resource):
    @ns.doc(params={
        "sort": {"enum": columns, "default": "id"},
        "order": {"enum": ["asc", "desc"], "default": "asc"}})
    @ns.marshal_list_with(row)
    def get(self):
        """Список услуг с сортировкой по выбранному полю."""
        key = request.args.get("sort", "id")
        order = request.args.get("order", "asc")
        if key not in columns or order not in ("asc", "desc"):
            abort(400, "Проверьте поле и направление сортировки")
        records, _ = data()
        return sorted(records.values(), key=lambda x: x[key],
                      reverse=order == "desc")

    @ns.expect(schema, validate=True)
    @ns.marshal_with(row, code=201)
    def post(self):
        """Добавить услугу с новым номером."""
        item = read_body()
        records, ids = data()
        if len(records) >= 200:
            abort(409, "В каталоге уже 200 услуг")
        i = next(ids)
        records[i] = dict(id=i, **item)
        return records[i], 201


@ns.route("/services/<int:i>")
@ns.param("i", "Номер услуги")
@ns.response(404, "Услуга не найдена")
class Service(Resource):
    def find(self, i):
        records, _ = data()
        if i not in records:
            abort(404, "Услуга не найдена")
        return records

    @ns.marshal_with(row)
    def get(self, i):
        """Получить услугу по номеру."""
        return self.find(i)[i]

    @ns.expect(schema, validate=True)
    @ns.marshal_with(row)
    def put(self, i):
        """Заменить данные, сохранив номер."""
        records = self.find(i)
        records[i] = dict(id=i, **read_body())
        return records[i]

    @ns.response(204, "Услуга удалена")
    def delete(self, i):
        """Удалить услугу."""
        del self.find(i)[i]
        return "", 204


def summary(values):
    if not values:
        return dict(min=None, avg=None, max=None)
    return dict(min=min(values), avg=round(mean(values), 2),
                max=max(values))


numbers = api.model("Summary", {
    name: fields.Float for name in ("min", "avg", "max")
})
stats = api.model("Stats", {k: fields.Nested(numbers) for k in numeric})


@ns.route("/stats")
class Stats(Resource):
    @ns.response(200, "Статистика по полям", stats)
    def get(self):
        """Минимум, среднее и максимум по всем числовым полям."""
        records, _ = data()
        return {k: summary([r[k] for r in records.values()])
                for k in numeric}


register(app, api)

if __name__ == "__main__":
    app.run()
