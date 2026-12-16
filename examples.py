"""Верификация работы и учебные маршруты из разделов 3.1 и 3.2."""
from datetime import date
from hashlib import sha256
from math import isfinite
from os import getenv
from random import uniform

from flasgger import Swagger
from flask import Blueprint, render_template, session
from flask_restx import Resource, abort, fields


def register(app, api):
    @app.get("/verify")
    def verify():
        token = getenv("VERIFY_TOKEN", "").strip()
        html = render_template("verify.html", token=token, today=date.today().isoformat())
        # Для хеша убираем пустые строки и сжимаем пробелы внутри каждой строки.
        lines = (" ".join(line.split()) for line in html.split("\n"))
        body = "\n".join(line for line in lines if line)
        return html, 200, {"X-Verify-Hash": sha256(body.encode("utf-8")).hexdigest(),
                           "Cache-Control": "no-store", "X-Robots-Tag": "noindex"}

    # Раздел 3.1. Flasgger извлекает описание из строк документации.
    app.config["SWAGGER"] = {"auth": {}}
    Swagger(app, template={"info": {"title": "Примеры 3.1", "version": "1.0"}})
    site = Blueprint("sitepart", __name__)

    @app.get("/info/<about>/")
    def info(about):
        """Сведения о приложении
        ---
        parameters:
          - {in: path, name: about, type: string, required: true,
             enum: [all, version, author, year]}
        responses:
          200: {description: Сведения по ключу}
        """
        info = dict(author="main_author", version="1.0", year="2020")
        info["all"] = " ".join(info.values())
        return {about: info[about]} if about in info else ({"error": "key"}, 404)

    @site.get("/colors/<palette>/")
    def colors(palette):
        """Цвета палитры
        ---
        parameters:
          - {in: path, name: palette, type: string, required: true,
             enum: [all, rgb, cmyk]}
        responses:
          200: {description: Список цветов}
        """
        colors = {"rgb": ["red", "green", "blue"],
                  "cmyk": ["cyan", "magenta", "yellow", "black"]}
        if palette == "all":
            return colors
        if palette not in colors:
            return {"error": "palette"}, 404
        return {palette: colors[palette]}

    app.register_blueprint(site, url_prefix="/sitepart")

    # Раздел 3.2. Пространства имён, модель, параметр пути и шаблон.
    main = api.namespace("main", description="Пример GET и POST")
    part = api.namespace("part", description="Выбор записи")
    lists = api.namespace("list", description="Числовые массивы")
    person = api.model("Part", {"id": fields.String, "name": fields.String})
    people = [{"id": "1111", "name": "Alex"}]

    @main.route("/")
    class Main(Resource):
        def get(self):
            return {"status": "Got new data"}

        def post(self):
            return {"status": "Posted new data"}

    @part.route("/")
    class People(Resource):
        @part.marshal_list_with(person)
        def get(self):
            return people

    @part.route("/<int:id>")
    class Detail(Resource):
        @part.marshal_with(person)
        def get(self, id):
            for entry in people:
                if entry["id"] == str(id):
                    return entry
            abort(404, "id not found")

    @app.get("/templ/")
    def template():
        return "template"

    array = api.model("Array", {
        "len": fields.String(example="3"),
        "array": fields.List(fields.String, required=True,
                             min_items=1, max_items=40,
                             example=["11", "5", "3"])
    })

    @lists.route("/")
    class Array(Resource):
        def get(self):
            values = session.get("array", [1])
            return {"len": str(len(values)), "array": values}

        @lists.expect(array, validate=True)
        def post(self):
            """Принять числа, переданные строками."""
            try:
                values = list(map(float, api.payload["array"]))
            except (TypeError, ValueError):
                abort(400, "Ожидаются числа")
            if not 1 <= len(values) <= 40 or not all(map(isfinite, values)):
                abort(400, "Укажите от 1 до 40 конечных чисел")
            session["array"] = values
            return self.get()

    @lists.route("/minmax")
    class MinMax(Resource):
        def get(self):
            values = session.get("array", [1])
            return {"min": min(values), "max": max(values)}

    args = lists.parser()
    for key, kind, default in [("len", int, 7), ("minval", float, 1),
                               ("maxval", float, 12)]:
        args.add_argument(key, type=kind, default=default, location="args")

    @lists.route("/makerand")
    class Random(Resource):
        @lists.expect(args)
        def get(self):
            query = args.parse_args()
            n, lo, hi = query.len, query.minval, query.maxval
            if not (1 <= n <= 100 and -1e10 <= lo <= hi <= 1e10):
                abort(400, "Проверьте длину и границы")
            return {"len": n, "array": [uniform(lo, hi) for _ in range(n)]}
