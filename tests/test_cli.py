from pathlib import Path

import pytest

from url_shortener.cli import main
from url_shortener.generator import canonical_rotation, is_valid_code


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
    rows = capsys.readouterr().out.splitlines()
    assert len(rows) == 30
    assert len({row.split(" -> ")[1] for row in rows}) == 30
    assert "abracas -> https://mipt.ru" in rows
    codes = [row.split(" -> ")[0] for row in rows]
    generated = [code for code in codes if is_valid_code(code)]
    assert len(generated) == 15
    assert all(canonical_rotation(code) == code for code in generated)

    main(db + ["stats", "kvant"])
    stats = capsys.readouterr().out.splitlines()
    assert stats[0] == "Total visits: 33"
    assert [int(row.split(": ")[1]) for row in stats[1:]] == [1, 1, 2, 3, 5, 8, 13]

    for code, total in [
        ("abracas", 142),
        ("ozon", 128),
        ("chess", 0),
        ("expired-link", 12),
        ("disabled", 8),
    ]:
        main(db + ["stats", code])
        assert capsys.readouterr().out.splitlines()[0] == f"Total visits: {total}"

    for code, active in [
        ("temporary", True),
        ("expired-link", False),
        ("disabled", False),
    ]:
        main(db + ["show", code])
        assert f"Active: {active}" in capsys.readouterr().out

    with pytest.raises(SystemExit) as error:
        main(db + ["demo"])

    assert error.value.code == 2
    assert "Demo data requires an empty database" in capsys.readouterr().err
