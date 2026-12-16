import re
from datetime import date
from hashlib import sha256

import pytest
from app import app

url = "/api/services"
example = dict(name="Полировка волос", category="Уход",
               price=1500, minutes=45, discount=10)


@pytest.fixture
def client():
    return app.test_client()


def test_verify(client, monkeypatch):
    monkeypatch.delenv("VERIFY_TOKEN", raising=False)
    assert 'href="/verify"' in client.get("/").text
    empty = client.get("/verify?token=ignored")
    assert "ещё не задан" in empty.text and "ignored" not in empty.text
    assert '<h1>Верификация</h1>' in empty.text and '№ 2 · Вариант 9' in empty.text
    assert 'href="/">← К прайс-листу' in empty.text
    assert '/static/style.css' in empty.text and '.verification' in client.get('/static/style.css').text
    monkeypatch.setenv("VERIFY_TOKEN", "  TEST-ONLY-2  ")
    ready = client.get("/verify")
    assert "Token: <code>TEST-ONLY-2</code>" in ready.text
    assert "ещё не задан" not in ready.text
    assert ready.headers["X-Verify-Hash"] != empty.headers["X-Verify-Hash"]
    for response in (empty, ready):
        assert response.status_code == 200 and response.cache_control.no_store
        assert f"Date: <time>{date.today().isoformat()}</time>" in response.text
        lines = [re.sub(r"\s+", " ", s.strip()) for s in response.text.splitlines() if s.strip()]
        assert response.headers["X-Verify-Hash"] == sha256("\n".join(lines).encode()).hexdigest()
    monkeypatch.setenv("VERIFY_TOKEN", "<b>test</b>")
    assert "&lt;b&gt;test&lt;/b&gt;" in client.get("/verify").text


@pytest.mark.parametrize("field", ["id", *example])
@pytest.mark.parametrize("order", ["asc", "desc"])
def test_sort(client, field, order):
    result = client.get(f"{url}?sort={field}&order={order}")
    values = [r[field] for r in result.json]
    assert len(values) == 5
    assert values == sorted(values, reverse=order == "desc")


def test_crud(client):
    result = client.post(url, json=example)
    assert result.status_code == 201 and result.json == dict(example, id=6)
    path = url + "/6"
    assert client.get(path).json == result.json
    assert client.get("/api/stats").json["price"]["avg"] == 1666.67
    change = dict(example, price=1800)
    assert client.put(path, json=change).json == dict(change, id=6)
    assert client.get(path).json["price"] == 1800
    assert client.get("/api/stats").json["price"]["avg"] == 1716.67
    assert app.test_client().get(path).status_code == 404
    assert client.delete(path).status_code == 204
    assert client.get(path).status_code == 404
    assert client.delete(path).status_code == 404
    assert client.put(path, json=change).status_code == 404
    assert client.post(url, json=example).json["id"] == 7


def test_stats(client):
    assert client.get("/api/stats").json == {
        "id": dict(min=1, avg=3, max=5),
        "price": dict(min=900, avg=1700, max=3200),
        "minutes": dict(min=30, avg=50, max=90),
        "discount": dict(min=0, avg=6, max=15)}
    for i in range(1, 6):
        assert client.delete(f"{url}/{i}").status_code == 204
    assert client.get(url).json == []
    for field in client.get("/api/stats").json.values():
        assert field == dict(min=None, avg=None, max=None)


@pytest.mark.parametrize("patch", [
    {"price": 0}, {"minutes": -1}, {"price": True}, {"minutes": 481},
    {"discount": 101}, {"category": " "}, {"name": ""}, {"id": 1},
    {"price": "1800"}, {"price": 1.5}, {"name": "x" * 61}])
def test_invalid(client, patch):
    original = client.get(url).json
    assert client.post(url, json=example | patch).status_code == 400
    assert client.put(url + "/1", json=example | patch).status_code == 400
    assert client.get(url).json == original


def test_errors(client):
    assert client.get(url + "?sort=no").status_code == 400
    assert client.get(url + "?order=no").status_code == 400
    assert client.post(url, json={}).status_code == 400
    assert client.post(url, json=[]).status_code == 400
    assert client.post(url, data="text").status_code == 415


def test_docs(client):
    for path in ("/", "/docs/", "/apidocs/", "/templ/"):
        assert client.get(path).status_code == 200
    spec = client.get("/swagger.json").json["paths"]
    assert {"get", "post"} <= set(spec[url])
    assert {"get", "put", "delete"} <= set(spec[url + "/{i}"])
    assert "/api/stats" in spec
    assert "/info/{about}/" in client.get("/apispec_1.json").json["paths"]


def test_examples(client):
    assert client.get("/info/version/").json == {"version": "1.0"}
    assert client.get("/sitepart/colors/rgb/").json["rgb"] == ["red", "green", "blue"]
    assert client.get("/main/").json["status"] == "Got new data"
    assert client.post("/main/").json["status"] == "Posted new data"
    assert client.get("/part/1111").json == client.get("/part/").json[0]
    assert client.get("/part/123").status_code == 404
    body = {"len": "3", "array": ["11", "5", "3"]}
    assert client.post("/list/", json=body).status_code == 200
    assert client.get("/list/").json["array"] == [11, 5, 3]
    assert client.get("/list/minmax").json == {"min": 3, "max": 11}
    values = client.get("/list/makerand?len=7&minval=1&maxval=12").json["array"]
    assert len(values) == 7 and all(1 <= i <= 12 for i in values)
    assert client.get("/list/makerand?len=-1").status_code == 400
    assert client.post("/list/", json={"array": []}).status_code == 400
