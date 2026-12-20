import argparse
import sqlite3
from datetime import timedelta
from pathlib import Path

from url_shortener.database import SQLiteStorage
from url_shortener.demo import load_demo_data
from url_shortener.logging_config import configure_logging
from url_shortener.services import LinkService, utc_now


def main(argv: list[str] | None = None) -> None:
    """Run the Lyndon command-line interface."""
    parser = argparse.ArgumentParser(
        prog="lyndon",
        description="Create and manage short links.",
    )

    parser.add_argument(
        "--db",
        type=Path,
        default=Path("lyndon.db"),
        help="Path to the SQLite database",
    )

    commands = parser.add_subparsers(
        dest="command",
        required=True,
    )

    commands.add_parser("init", help="Initialize the database")
    commands.add_parser("demo", help="Load demonstration data")
    commands.add_parser("list", help="List all links")

    create = commands.add_parser("create", help="Create a short link")
    create.add_argument("url", help="Destination URL")
    create.add_argument("-a", "--alias", help="Custom alias")
    create.add_argument("-t", "--hours", type=int, help="Lifetime in hours")

    for name in ("show", "disable", "stats"):
        commands.add_parser(name).add_argument("code")

    args = parser.parse_args(argv)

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
