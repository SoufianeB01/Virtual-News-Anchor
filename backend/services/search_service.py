from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlsplit
import urllib.request
from ddgs import DDGS
import trafilatura

# Google eerst, Yahoo en Bing als reserve. De zoekmachines weigeren soms even, daarom daarna nog één ronde.
ZOEKMACHINES = ["google", "yahoo", "bing", "google", "yahoo"]

# Alleen van deze sites halen we de hele pagina op. Van andere resultaten gebruiken we het korte
# stukje tekst van de zoekmachine. Zo kan de server nooit naar een willekeurig (intern) adres gaan.
VEILIGE_SITES = ("wikipedia.org", "nos.nl", "nu.nl", "rijksoverheid.nl", "cbs.nl", "schooltv.nl")


def veilige_url(url):
    try:
        delen = urlsplit(url)
        host = (delen.hostname or "").lower()
        return (
            delen.scheme == "https"
            and delen.port in (None, 443)
            and any(host == s or host.endswith("." + s) for s in VEILIGE_SITES)
        )
    except ValueError:
        return False


class _VeiligeRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not veilige_url(newurl):
            return None  # doorsturen naar een andere site volgen we niet
        return super().redirect_request(req, fp, code, msg, headers, newurl)


_opener = urllib.request.build_opener(_VeiligeRedirect)


def paginatekst(url):
    """Haalt de tekst van een vertrouwde pagina op. Geeft "" terug als dat niet mag of niet lukt."""
    if not veilige_url(url):
        return ""
    try:
        verzoek = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 Nieuwslezer"})
        with _opener.open(verzoek, timeout=5) as antwoord:
            pagina = antwoord.read(3_000_000).decode("utf-8", "replace")
        return (trafilatura.extract(pagina) or "")[:2500]
    except Exception:
        return ""


def zoek_web(zoekopdracht, aantal=5):
    """Zoekt op internet. Geeft een lijst van (titel, url, tekst) terug, leeg als er niets is gevonden."""
    resultaten = []
    for machine in ZOEKMACHINES:
        try:
            gevonden = DDGS(timeout=8).text(
                zoekopdracht, region="nl-nl", safesearch="on", max_results=aantal, backend=machine
            ) or []
        except Exception as e:
            print(f"Zoeken via {machine} mislukt: {type(e).__name__}")
            continue
        resultaten = [r for r in gevonden if r.get("href", "").startswith(("http://", "https://"))]
        if resultaten:
            break
    if not resultaten:
        return []

    # Van de bovenste resultaten ook de paginatekst ophalen, allemaal tegelijk.
    with ThreadPoolExecutor(max_workers=3) as pool:
        paginas = list(pool.map(paginatekst, [r["href"] for r in resultaten[:3]]))
    lijst = []
    for i, r in enumerate(resultaten):
        stukken = [r.get("body", ""), paginas[i] if i < len(paginas) else ""]
        lijst.append((r.get("title", ""), r["href"], "\n".join(s for s in stukken if s)))
    return lijst
