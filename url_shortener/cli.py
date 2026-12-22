import argparse
import sqlite3
from datetime import timedelta
from importlib.metadata import version
from pathlib import Path

from url_shortener.database import SQLiteStorage
from url_shortener.demo import load_demo_data
from url_shortener.logging_config import configure_logging
from url_shortener.services import LinkService, utc_now


def main(argv: list[str] | None = None) -> None:
    """Run the Lyndon command-line interface."""
    parser = argparse.ArgumentParser(
        prog="lyndon",
        description=(
            "Lyndon — URL Shortener\nA URL shortener based on combinatorics on words."
        ),
        formatter_class=argparse.RawTextHelpFormatter,
        epilog="""
Examples:
  lyndon init
  lyndon demo
  lyndon create https://mipt.ru
  lyndon create https://mipt.ru -a mipt -t 24
  lyndon list
  lyndon show abracas
  lyndon stats abracas
  lyndon disable abracas
  lyndon serve
  lyndon serve --db showcase.db

Web interface:
  http://127.0.0.1:8000/

API documentation:
  http://127.0.0.1:8000/docs

Use 'lyndon COMMAND --help' for more information.
""",
    )

    parser.add_argument(
        "--version",
        action="version",
        version=f"Lyndon {version('url-shortener')}",
    )

    parser.add_argument(
        "--db",
        type=Path,
        default=Path("lyndon.db"),
        metavar="PATH",
        help="SQLite database path (default: lyndon.db)",
    )

    commands = parser.add_subparsers(
        title="Commands",
        dest="command",
        required=True,
        metavar="COMMAND",
    )

    commands.add_parser(
        "init",
        help="Initialize the SQLite database",
    )

    commands.add_parser(
        "demo",
        help="Load 30 demonstration links",
        description="Load sample links and seven days of visit statistics "
        "into an empty database.",
    )

    create = commands.add_parser(
        "create",
        help="Create a short link",
        description="Create a generated short link or a custom alias.",
        epilog="Example: lyndon create https://mipt.ru -a mipt -t 24",
    )

    create.add_argument(
        "url",
        help="Destination URL (HTTP or HTTPS)",
    )

    create.add_argument(
        "-a",
        "--alias",
        help="Custom alias (3–32 characters)",
    )

    create.add_argument(
        "-t",
        "--hours",
        type=int,
        help="Lifetime in hours (default: no expiration)",
    )

    commands.add_parser(
        "list",
        help="List all stored links",
    )

    code_commands = {
        "show": "Show link details and expiration",
        "disable": "Permanently disable a link",
        "stats": "Show daily visit statistics",
    }

    for name, description in code_commands.items():
        command = commands.add_parser(
            name,
            help=description,
            description=description,
            epilog=f"Example: lyndon {name} abracas",
        )

        command.add_argument(
            "code",
            help="Generated short code or custom alias",
        )

    serve = commands.add_parser(
        "serve",
        help="Start the web interface and REST API",
        description="Start the local Lyndon server at http://127.0.0.1:8000/",
        epilog="Example: lyndon serve --db showcase.db",
    )

    serve.add_argument(
        "--db",
        type=Path,
        default=argparse.SUPPRESS,
        metavar="PATH",
        help="Path to the SQLite database",
    )

    args = parser.parse_args(argv)

    if args.command == "serve":
        import uvicorn

        from url_shortener.api import create_app

        uvicorn.run(create_app(args.db), host="127.0.0.1", port=8000)
        return

    configure_logging()

    storage = SQLiteStorage(args.db)
    service = LinkService(storage)

    try:
        storage.initialize()

        match args.command:
            case "init":
                print(f"Database ready: {args.db}")

            case "demo":
                load_demo_data(storage)
                print("Demo data loaded successfully.")

            case "create":
                expires = None

                if args.hours is not None:
                    if args.hours <= 0:
                        parser.error("Hours must be positive.")

                    expires = utc_now() + timedelta(hours=args.hours)

                link = service.create_link(args.url, args.alias, expires)

                print(f"Code: {link.code}")

            case "list":
                links = service.list_links()

                if not links:
                    print("No links yet.")

                for item in links:
                    print(f"{item.code} -> {item.original_url}")

            case "show":
                link = service.get_link(args.code)

                print(f"{link.code} -> {link.original_url}")
                print(f"Active: {link.is_active(utc_now())}")
                print(f"Expires: {link.expires_at or 'never'}")

            case "disable":
                service.disable_link(args.code)

                print("Link disabled.")

            case "stats":
                stats = service.get_stats(args.code)

                print(f"Total visits: {sum(stats.values())}")

                for day, count in stats.items():
                    print(f"{day}: {count}")

    except (
        ValueError,
        LookupError,
        RuntimeError,
        sqlite3.Error,
        OverflowError,
    ) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
