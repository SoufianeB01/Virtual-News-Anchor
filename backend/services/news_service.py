import html
import re
import urllib.request
import feedparser
import trafilatura
from datetime import datetime, timezone
from cachetools import TTLCache, cached
from config import RSS_URL, AANTAL_IN_FEED


def schoon(tekst):
    """Haalt HTML tags weg uit een RSS samenvatting."""
    tekst = re.sub(r"<[^>]+>", " ", tekst)
    tekst = html.unescape(tekst)
    return re.sub(r"\s+", " ", tekst).strip()


def publicatiedatum(entry):
    """Geeft de publicatiedatum terug in ISO-formaat."""
    datum = entry.get("published_parsed")

    if not datum:
        return None

    return datetime(
        *datum[:6],
        tzinfo=timezone.utc
    ).isoformat()


@cached(TTLCache(maxsize=1, ttl=300))
def _haal_feed():
    """Haalt de laatste artikelen uit de RSS feed. Wordt 5 minuten onthouden.
    Lukt het niet, dan geeft deze functie een fout. Fouten worden niet onthouden,
    dus de volgende keer wordt het gewoon opnieuw geprobeerd."""
    verzoek = urllib.request.Request(
        RSS_URL,
        headers={"User-Agent": "Mozilla/5.0 Nieuwslezer"}
    )

    with urllib.request.urlopen(verzoek, timeout=15) as antwoord:
        feed = feedparser.parse(antwoord.read())

    items = []

    for e in feed.entries[:AANTAL_IN_FEED]:
        if e.get("link") and e.get("title"):
            items.append(
                {
                    "titel": e.get("title", ""),
                    "samenvatting": schoon(e.get("summary", "")),
                    "link": e.get("link", ""),
                    "datum": publicatiedatum(e),
                }
            )

    if not items:
        raise RuntimeError("Geen artikelen in de feed")

    return items


def haal_nieuws():
    try:
        return _haal_feed()
    except Exception as e:
        print(f"RSS ophalen mislukt: {e}")
        return []


def haal_html(url, timeout=10):
    """Downloadt een webpagina. Veel sneller dan trafilatura.fetch_url (gemeten bij NOS: 0,2 s
    in plaats van 31 s) en wacht nooit langer dan timeout seconden."""
    verzoek = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0 Nieuwslezer"}
    )

    with urllib.request.urlopen(verzoek, timeout=timeout) as antwoord:
        return antwoord.read(3_000_000).decode("utf-8", "replace")


def haal_artikel_op(url):
    """Haalt de hoofdtekst en titel van een artikelpagina op. Geeft (titel, tekst) of None."""
    try:
        html = haal_html(url)

        if not html:
            return None

        tekst = trafilatura.extract(
            html,
            include_comments=False,
            include_tables=False
        )

        if not tekst:
            return None

        titel = ""

        try:
            meta = trafilatura.extract_metadata(html)
            titel = (meta.title or "") if meta else ""
        except Exception:
            pass

        return titel, tekst

    except Exception:
        return None
