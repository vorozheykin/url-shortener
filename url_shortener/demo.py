from datetime import timedelta

from url_shortener.generator import calculate_check_digit, canonical_rotation
from url_shortener.services import LinkService, LinkStorage, utc_now

# Six-symbol seeds give the same generated codes on every demo run.
GENERATED = (
    ("abraca", "https://mipt.ru", 142),
    ("ymaps1", "https://yandex.ru/maps/", 124),
    ("twogis", "https://2gis.ru/", 29),
    ("cinema", "https://www.kinopoisk.ru/", 96),
    ("iviflm", "https://www.ivi.ru/", 53),
    ("melody", "https://music.yandex.ru/", 187),
    ("events", "https://www.afisha.ru/", 61),
    ("smiles", "https://www.smeshariki.ru/", 83),
    ("reader", "https://bookmate.ru/", 37),
    ("books1", "https://www.rsl.ru/", 24),
    ("museum", "https://rusmuseum.ru/", 42),
    ("palace", "https://www.peterhofmuseum.ru/", 58),
    ("cosmos", "https://www.planetarium-moscow.ru/", 72),
    ("flight", "https://www.aviasales.ru/", 75),
    ("hotels", "https://ostrovok.ru/", 46),
)

ALIASES = (
    ("tutu", "https://www.tutu.ru/", 38),
    ("aeroflot", "https://www.aeroflot.ru/", 45),
    ("meteo", "https://yandex.ru/pogoda/", 91),
    ("ozon", "https://www.ozon.ru/", 128),
    ("lamoda", "https://www.lamoda.ru/", 32),
    ("auto", "https://auto.ru/", 57),
    ("cdek", "https://www.cdek.ru/", 19),
    ("khl", "https://www.khl.ru/", 64),
    ("sports", "https://www.sports.ru/", 55),
    ("chess", "https://ruchess.ru/", 0),
    ("temporary", "https://www.kassir.ru/", 5),
    ("pizza", "https://dodopizza.ru/", 81),
    ("kvant", "https://kvantik.com/", 33),
    ("expired-link", "https://www.detmir.ru/", 12),
    ("disabled", "https://www.fontanka.ru/", 8),
)


def load_demo_data(storage: LinkStorage) -> None:
    """Load 30 destinations and synthetic visits across seven UTC dates."""
    if storage.list_links():
        raise ValueError("Demo data requires an empty database.")

    now = utc_now()
    start = now - timedelta(days=6)
    current = start
    codes = (
        canonical_rotation(seed + calculate_check_digit(seed))
        for seed, _, _ in GENERATED
    )
    service = LinkService(storage, clock=lambda: current, generator=lambda: next(codes))
    expiry = {
        "temporary": now + timedelta(days=1),
        "expired-link": now - timedelta(days=1),
    }

    visits: dict[str, int] = {}
    for _, url, total in GENERATED:
        visits[service.create_link(url).code] = total

    for alias, url, total in ALIASES:
        service.create_link(url, alias, expiry.get(alias))
        visits[alias] = total

    for code, total in visits.items():
        if code == "kvant":
            counts = [1, 1, 2, 3, 5, 8, 13]
        elif code == "expired-link":
            counts = [3, 4, 2, 1, 2, 0, 0]
        else:
            # Weight weekdays for education and weekends for leisure.
            education = code == "abracas"
            weights = []
            for day in range(7):
                weekend = (start + timedelta(days=day)).weekday() >= 5
                weights.append(2 if weekend != education else 1)
            counts = [total * weight // sum(weights) for weight in weights]
            for day in range(total - sum(counts)):
                counts[day] += 1

        for day, count in enumerate(counts):
            current = start + timedelta(days=day)
            for _ in range(count):
                service.resolve(code)

    service.disable_link("disabled")
