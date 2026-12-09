import json
import re
from html import unescape
from urllib.parse import urlencode, urlparse
from urllib.request import Request, urlopen
from cachetools import TTLCache, cached
from threading import RLock


API_URL = "https://commons.wikimedia.org/w/api.php"
TIMEOUT = 5

TOEGESTANE_LICENTIES = {
    "CC BY 2.0",
    "CC BY 2.5",
    "CC BY 3.0",
    "CC BY 4.0",
    "CC BY-SA 2.0",
    "CC BY-SA 2.5",
    "CC BY-SA 3.0",
    "CC BY-SA 4.0",
    "CC0",
    "CC0 1.0",
    "Public domain"
}

TOEGESTANE_FORMATEN = {
    "image/jpeg",
    "image/png",
    "image/webp",
    "image/svg+xml"
}

MAX_ORIGINELE_GROOTTE = 2_000_000

CACHE = TTLCache(maxsize=100, ttl=3600)
CACHE_LOCK = RLock()


def schone_tekst(tekst):
    """Verwijder HTML uit de metadata van Wikimedia."""
    tekst = re.sub(r"<[^>]+>", " ", tekst or "")
    return " ".join(unescape(tekst).split())


def metadata_waarde(metadata, naam):
    return schone_tekst(
        metadata.get(naam, {}).get("value", "")
    )


def veilige_url(url, domeinen):
    """Controleer de URL en gebruik uitsluitend HTTPS."""

    if not url:
        return ""

    url = url.strip()

    if url.startswith("//"):
        url = "https:" + url

    if url.startswith("http://"):
        url = "https://" + url[7:]

    try:
        parsed = urlparse(url)

        if (
            parsed.scheme == "https"
            and parsed.hostname in domeinen
            and not parsed.username
            and not parsed.password
        ):
            return url

    except ValueError:
        pass

    return ""


def afwijzen(titel, reden):
    print(f"[Wikimedia] Afgewezen: {titel} | {reden}")


@cached(CACHE, lock=CACHE_LOCK)
def _zoek_afbeeldingen(zoekterm):
    """Zoek afbeeldingen met bruikbare licentiegegevens."""

    parameters = {
        "action": "query",
        "format": "json",
        "generator": "search",
        "gsrsearch": zoekterm,
        "gsrnamespace": 6,
        "gsrlimit": 12,
        "prop": "imageinfo",
        "iiprop": "url|extmetadata|mime|size",
        "iiurlwidth": 500
    }

    url = f"{API_URL}?{urlencode(parameters)}"

    request = Request(
        url,
        headers={
            "User-Agent": "Virtual-News-Anchor/1.0 (Educational prototype)"
        }
    )

    with urlopen(request, timeout=TIMEOUT) as response:
        data = json.load(response)

    if "error" in data:
        raise RuntimeError(
            data["error"].get("info", "Onbekende API-fout")
        )

    paginas = data.get("query", {}).get("pages", {})

    paginas = sorted(
        paginas.values(),
        key=lambda pagina: pagina.get("index", 999)
    )

    afbeeldingen = []

    for pagina in paginas:
        bestandsnaam = pagina.get("title", "")
        informatie = pagina.get("imageinfo", [])

        if not informatie:
            afwijzen(bestandsnaam, "Geen afbeeldingsinformatie")
            continue

        info = informatie[0]
        metadata = info.get("extmetadata", {})

        licentie = metadata_waarde(
            metadata, "LicenseShortName"
        )

        if licentie not in TOEGESTANE_LICENTIES:
            afwijzen(bestandsnaam, f"Licentie: {licentie}")
            continue

        mime = info.get("mime", "")

        if mime not in TOEGESTANE_FORMATEN:
            afwijzen(bestandsnaam, "Ongeldig bestandsformaat")
            continue

        is_svg = mime == "image/svg+xml"

        if info.get("width", 0) < 300:
            afwijzen(bestandsnaam, "Afbeelding te klein")
            continue

        beperkingen = metadata_waarde(
            metadata, "Restrictions"
        )

        if beperkingen:
            if beperkingen.casefold().strip() == "trademarked":
                print(
                    f"[Wikimedia] Merkrecht: {bestandsnaam} | "
                    "Uitsluitend informatief gebruik"
                )
            else:
                afwijzen(bestandsnaam, f"Beperkingen: {beperkingen}")
                continue

        maker = (
            metadata_waarde(metadata, "Attribution")
            or metadata_waarde(metadata, "Artist")
        )

        afbeelding_url = veilige_url(
            info.get("thumburl", ""),
            {"upload.wikimedia.org", "thumb.wikimedia.org"}
        )

        # SVG-bestanden uitsluitend via een PNG-thumbnail tonen.
        # Gebruik nooit het originele SVG-bestand.
        if is_svg:
            if (
                not afbeelding_url
                or not urlparse(afbeelding_url).path.lower().endswith(".png")
            ):
                afwijzen(bestandsnaam, "Geen PNG-thumbnail voor SVG")
                continue

            print(f"[Wikimedia] SVG-thumbnail beschikbaar: {bestandsnaam}")

        # Gebruik het origineel alleen als de thumbnail
        # ontbreekt, het geen SVG is en het bestand niet te groot is.
        elif not afbeelding_url:
            grootte = info.get("size", 0)

            if 0 < grootte <= MAX_ORIGINELE_GROOTTE:
                afbeelding_url = veilige_url(
                    info.get("url", ""),
                    {"upload.wikimedia.org"}
                )

        if not afbeelding_url:
            afwijzen(bestandsnaam, "Geen bruikbare afbeeldings-URL")
            continue

        bron_url = veilige_url(
            info.get("descriptionurl", ""),
            {"commons.wikimedia.org"}
        )

        if not bron_url:
            afwijzen(bestandsnaam, "Geen geldige bron-URL")
            continue

        licentie_url = veilige_url(
            metadata_waarde(metadata, "LicenseUrl"),
            {"creativecommons.org", "www.creativecommons.org"}
        )

        if licentie != "Public domain":
            if not maker:
                afwijzen(bestandsnaam, "Maker ontbreekt")
                continue

            if not licentie_url:
                afwijzen(bestandsnaam, "Licentie-URL ontbreekt")
                continue

        titel = (
            metadata_waarde(metadata, "ObjectName")
            or bestandsnaam.removeprefix("File:")
        )

        afbeeldingen.append({
            "type": "afbeelding",
            "titel": titel,
            "url": afbeelding_url,
            "bron": "Wikimedia Commons",
            "bron_url": bron_url,
            "maker": maker or "Onbekend",
            "licentie": licentie,
            "licentie_url": licentie_url,
            "beschrijving": metadata_waarde(
                metadata, "ImageDescription"
            )[:500]
        })

        print(f"[Wikimedia] Geaccepteerd: {titel} | {licentie}")

    print(
        f"[Wikimedia] '{zoekterm}': "
        f"{len(afbeeldingen)} van {len(paginas)} "
        "kandidaten geschikt"
    )

    return afbeeldingen


def zoek_afbeeldingen(zoekterm):
    """Zoek afbeeldingen en vang tijdelijke API-fouten op."""

    zoekterm = zoekterm.strip()

    if not zoekterm or len(zoekterm) > 150:
        return []

    try:
        return _zoek_afbeeldingen(zoekterm)

    except Exception as error:
        print(f"[Wikimedia] Zoeken mislukt: {error}")
        return []
