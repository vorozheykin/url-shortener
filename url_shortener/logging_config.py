import logging
import os


def configure_logging() -> None:
    """Configure application logging."""
    level = os.getenv("LYNDON_LOG_LEVEL", "WARNING").upper()

    logging.basicConfig(
        format="%(asctime)s %(levelname)s %(name)s: %(message)s"
    )

    logging.getLogger("url_shortener").setLevel(level)