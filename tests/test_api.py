from pathlib import Path
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from url_shortener.api import create_app
from url_shortener.cli import main


def test_api_workflow(tmp_path: Path) -> None:
    with TestClient(
        create_app(tmp_path / "test.db"),
        follow_redirects=False,
    ) as client:
        data = {
            "url": "https://mipt.ru",
            "alias": "course",
        }

        assert client.post("/links", json=data).status_code == 201
        assert client.post("/links", json=data).status_code == 409

        assert client.get("/links").json()[0]["code"] == "course"

        assert client.get("/links/course").json()["original_url"] == data["url"]

        assert client.patch("/links/course/disable").status_code == 204

        assert client.get("/s/course").status_code == 410
        assert client.get("/links/course/stats").json() == {}

        assert client.get("/s/unknown-link").status_code == 404
        assert client.get("/s/abracat").status_code == 400


def test_rotated_redirect(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    db = tmp_path / "test.db"

    with TestClient(create_app(db), follow_redirects=False) as client:
        response = client.post(
            "/links",
            json={"url": "https://github.com"},
        )

        code = response.json()["code"]
        rotated = code[1:] + code[:1]

        redirect = client.get(f"/s/{rotated}")

        assert redirect.status_code == 302
        assert redirect.headers["location"] == "https://github.com"

    main(["--db", str(db), "stats", code])

    assert "Total visits: 1" in capsys.readouterr().out


def test_web_home(tmp_path: Path) -> None:
    with TestClient(create_app(tmp_path / "web.db")) as client:
        home = client.get("/")

        assert home.status_code == 200
        assert home.headers["content-type"].startswith("text/html")
        assert "Shorten a link" in home.text
        assert client.get("/docs").status_code == 200
        assert "/" not in client.get("/openapi.json").json()["paths"]


@pytest.mark.parametrize(
    "command",
    ["serve --db demo.db", "--db demo.db serve", "serve"],
)
def test_serve_uses_cli_database(
    command: str,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.chdir(tmp_path)

    db = "demo.db" if "--db" in command else "lyndon.db"

    main(["--db", db, "create", "https://mipt.ru", "-a", "mipt"])

    with patch("uvicorn.run") as run:
        main(command.split())

    run.assert_called_once()

    assert run.call_args.kwargs == {
        "host": "127.0.0.1",
        "port": 8000,
    }

    with TestClient(run.call_args.args[0]) as client:
        assert client.get("/links/mipt").json()["original_url"] == "https://mipt.ru"
