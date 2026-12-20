from url_shortener.services import LinkService, LinkStorage


def load_demo_data(storage: LinkStorage) -> None:
    """Populate an empty database with demonstration data."""
    service = LinkService(storage, generator=lambda: "abracas")

    if service.list_links():
        raise ValueError("Demo data requires an empty database.")

    service.create_link("https://mipt.ru")
    service.create_link("https://github.com", alias="github")
    service.create_link("https://python.org", alias="python")
    service.create_link("https://example.com", alias="disabled")

    service.disable_link("disabled")

    for _ in range(3):
        service.resolve("abracas")

    for _ in range(2):
        service.resolve("github")
