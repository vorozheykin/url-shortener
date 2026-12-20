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
