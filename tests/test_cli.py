from pathlib import Path

import pytest

from url_shortener.cli import main


def test_cli_workflow(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    db = ["--db", str(tmp_path / "test.db")]

    main(db + ["init"])

    main(db + ["create", "https://mipt.ru", "-a", "mipt", "-t", "24"])
    assert "Code: mipt" in capsys.readouterr().out

    main(db + ["list"])
    assert "mipt -> https://mipt.ru" in capsys.readouterr().out

    main(db + ["disable", "mipt"])

    main(db + ["show", "mipt"])
    assert "Active: False" in capsys.readouterr().out

    main(db + ["stats", "mipt"])
    assert "Total visits: 0" in capsys.readouterr().out


def test_invalid_hours(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    with pytest.raises(SystemExit) as error:
        main(
            [
                "--db",
                str(tmp_path / "test.db"),
                "create",
                "https://mipt.ru",
                "-t",
                "0",
            ]
        )

    assert error.value.code == 2
    assert "Hours must be positive" in capsys.readouterr().err


def test_demo_data(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    db = ["--db", str(tmp_path / "demo.db")]

    main(db + ["demo"])
    assert "Demo data loaded successfully." in capsys.readouterr().out

    main(db + ["list"])
    output = capsys.readouterr().out
    assert "abracas -> https://mipt.ru" in output
    assert "github -> https://github.com" in output
    assert "python -> https://python.org" in output
    assert "disabled -> https://example.com" in output

    main(db + ["stats", "abracas"])
    assert "Total visits: 3" in capsys.readouterr().out

    main(db + ["stats", "github"])
    assert "Total visits: 2" in capsys.readouterr().out

    main(db + ["show", "disabled"])
    assert "Active: False" in capsys.readouterr().out

    with pytest.raises(SystemExit) as error:
        main(db + ["demo"])

    assert error.value.code == 2
    assert "Demo data requires an empty database" in capsys.readouterr().err
