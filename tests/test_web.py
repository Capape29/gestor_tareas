from html.parser import HTMLParser


class Page(HTMLParser):
    def __init__(self, client):
        super().__init__()
        self.elements = []
        self.feed(client.get("/").text)

    def has(self, tag, **attributes):
        return any(
            name == tag and attributes.items() <= attrs.items()
            for name, attrs in self.elements
        )

    def handle_starttag(self, tag, attrs):
        self.elements.append((tag, dict(attrs)))


def test_home_returns_html(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")
    assert Page(client).has("html", lang="es")


def test_home_contains_task_form(client):
    page = Page(client)
    assert page.has("form")
    for tag, name in [("input", "title"), ("textarea", "description"), ("select", "priority")]:
        assert page.has(tag, id=name, name=name)
        assert page.has("label", **{"for": name})
    assert page.has("input", name="title", required=None)
    assert page.has("option", value="media", selected=None)
    assert page.has("button", type="submit")


def test_home_contains_task_list(client):
    page = Page(client)
    assert page.has("div", id="tasks")
    assert page.has("p", id="empty", hidden=None)


def test_home_contains_feedback_regions(client):
    page = Page(client)
    assert page.has("p", role="status")
    assert page.has("p", role="alert")


def test_stylesheet_is_available(client):
    path = "/static/css/styles.css"
    assert Page(client).has("link", rel="stylesheet", href=path)
    response = client.get(path)
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/css")
    assert response.content


def test_app_script_is_available(client):
    path = "/static/js/app.js"
    assert Page(client).has("script", type="module", src=path)
    response = client.get(path)
    assert response.status_code == 200
    assert "javascript" in response.headers["content-type"]
    assert response.content


def test_api_script_is_available(client):
    response = client.get("/static/js/api.js")
    assert response.status_code == 200
    assert "javascript" in response.headers["content-type"]
    assert response.content


def test_missing_static_file_returns_404(client):
    assert client.get("/static/missing.css").status_code == 404


def test_home_does_not_accept_post(client):
    assert client.post("/").status_code == 405


def test_web_does_not_interfere_with_tasks_api(client):
    created = client.post("/api/tasks", json={"title": "Tarea de prueba"})
    assert created.status_code == 201
    assert client.get("/").status_code == 200
    assert client.get("/api/tasks").json() == [created.json()]
    for path in ["/health", "/docs", "/redoc"]:
        assert client.get(path).status_code == 200
    paths = client.get("/openapi.json").json()["paths"]
    assert set(paths) == {"/health", "/api/tasks", "/api/tasks/{id}"}
    assert set(paths["/api/tasks"]) == {"get", "post"}
    assert set(paths["/api/tasks/{id}"]) == {"patch", "delete"}
