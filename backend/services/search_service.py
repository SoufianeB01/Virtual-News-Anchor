from concurrent.futures import ThreadPoolExecutor
from ddgs import DDGS
import trafilatura
from services.news_service import haal_html

def zoek_web(zoekopdracht, aantal=5):
    """Zoekt op internet via DuckDuckGo. Geeft een lijst van (titel, url, tekst) terug."""
    try:
        resultaten = DDGS(timeout=8).text(
            zoekopdracht, region="nl-nl", safesearch="on", max_results=aantal
        ) or []
    except Exception:
        return []
    resultaten = [r for r in resultaten if r.get("href")]

    def paginatekst(url):
        """Haalt de tekst van een pagina op, maar wacht nooit langer dan een paar seconden."""
        try:
            return (trafilatura.extract(haal_html(url, timeout=5)) or "")[:2500]
        except Exception:
            return ""

    # Van de bovenste twee resultaten ook de paginatekst ophalen, allebei tegelijk.
    with ThreadPoolExecutor(max_workers=2) as pool:
        paginas = list(pool.map(paginatekst, [r["href"] for r in resultaten[:2]]))
    lijst = []
    for i, r in enumerate(resultaten):
        inhoud = (paginas[i] if i < len(paginas) else "") or r.get("body", "")
        lijst.append((r.get("title", ""), r["href"], inhoud))
    return lijst

