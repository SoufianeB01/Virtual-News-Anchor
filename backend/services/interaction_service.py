import random
import re
import json
from google.genai import types
from config import AANTAL_RONDES, MODELLEN
from constants.interactions import *
from constants.safety import VEILIGHEID
from prompts.chat_prompts import SYSTEEM
from prompts.interaction_prompts import UITDAGING_OPDRACHT
from services.session import S
from services.gemini_service import get_client, veilig_llm
from services.safety_service import anoniem, controleer_en_antwoord
from services.chat_service import voeg_toe, afwijzen
from services.news_service import haal_nieuws

def lees_uitdagingen(data):
    """Zet het antwoord van Gemini om in een lijst vragen. Slechte vragen vallen af."""
    pool = []
    for q in data.get("meerkeuze") or []:
        opties = [str(o).strip() for o in q.get("opties") or []]
        j = q.get("juist", -1)
        if q.get("vraag") and 2 <= len(opties) <= 5 and all(opties) and isinstance(j, int) and 0 <= j < len(opties):
            goed = opties[j]
            random.shuffle(opties)  # anders is het goede antwoord vaak de eerste optie
            pool.append({"soort": "meerkeuze", "tekst": q["vraag"], "opties": opties,
                         "juist": opties.index(goed), "uitleg": q.get("uitleg", "")})
    for q in data.get("waar_niet_waar") or []:
        if q.get("bewering") and isinstance(q.get("waar"), bool):
            pool.append({"soort": "waar_niet_waar", "tekst": q["bewering"], "waar": q["waar"], "uitleg": q.get("uitleg", "")})
    for s in data.get("stellingen") or []:
        if s.strip():
            pool.append({"soort": "stelling", "tekst": s.strip()})
    schaal = data.get("schaal") or {}
    if schaal.get("vraag"):
        pool.append({"soort": "schaal", "tekst": schaal["vraag"],
                     "laag": schaal.get("laag") or "Helemaal niet", "hoog": schaal.get("hoog") or "Heel erg"})
    for v in data.get("open") or []:
        if v.strip():
            pool.append({"soort": "open", "tekst": v.strip()})
    return pool


def kies_rondes(pool):
    """Kiest willekeurig AANTAL_RONDES vragen: altijd minstens één kennisvraag en één meningsvraag."""
    kennis = [u for u in pool if u["soort"] in KENNIS]
    mening = [u for u in pool if u["soort"] not in KENNIS]
    random.shuffle(kennis)
    random.shuffle(mening)
    gekozen = [groep.pop() for groep in (kennis, mening) if groep]
    rest = kennis + mening
    random.shuffle(rest)
    gekozen += rest[: AANTAL_RONDES - len(gekozen)]
    random.shuffle(gekozen)
    return gekozen


def maak_uitdagingen():
    client = get_client()
    config = types.GenerateContentConfig(
        system_instruction=SYSTEEM, safety_settings=VEILIGHEID, temperature=0.9,
        response_mime_type="application/json", response_schema=UITDAGING_SCHEMA,
    )
    opdracht = f"Artikel:\n{S.artikel}\n\n{UITDAGING_OPDRACHT}"
    for model in MODELLEN:
        try:
            antwoord = client.models.generate_content(model=model, contents=opdracht, config=config)
            pool = lees_uitdagingen(json.loads(antwoord.text or "{}"))
            if len(pool) >= 2:
                return kies_rondes(pool)
        except Exception:
            continue
    return [dict(u) for u in RESERVE]


def vraag_tekst(u):
    return f"{random.choice(INTRO[u['soort']])} {u['tekst']}"


def score_tekst():
    kennis = [r for r in S.rondes if r["soort"] in KENNIS]
    return f"{sum(1 for r in kennis if r['goed'])}/{len(kennis)}" if kennis else ""


def start_spel():
    S.uitdagingen = maak_uitdagingen()
    S.stap, S.keuze, S.rondes = 0, None, []
    voeg_toe(
        "assistant",
        f"Oké, tijd voor een spelletje! Ik heb {len(S.uitdagingen)} vragen voor je. Soms over wat er "
        f"gebeurde, soms over wat jij ervan vindt. {vraag_tekst(S.uitdagingen[0])}",
    )
    S.fase = "spel"


def noteer(u, antwoord, goed=None, toelichting=""):
    S.rondes.append({"soort": u["soort"], "vraag": u["tekst"], "antwoord": antwoord,
                     "goed": goed, "toelichting": anoniem(toelichting)})


def kies_volgend_artikel():
    """Kiest een ander artikel uit de feed om daarna te lezen, of None als dat niet lukt."""
    andere = [a for a in haal_nieuws() if a["link"] != S.bron]
    # Liever geen dagoverzicht (Wekdienst) of liveblog, want dat is geen los nieuwsartikel.
    gewoon = [a for a in andere if not re.search(r"^wekdienst|liveblog", a["titel"], re.IGNORECASE)]
    return random.choice(gewoon or andere) if andere else None


def volgende(reactie):
    """Reageert op het antwoord en stelt in hetzelfde bericht de volgende vraag,
    zodat de avatar alles in één keer uitspreekt."""
    S.stap += 1
    S.keuze = None
    if S.stap < len(S.uitdagingen):
        voeg_toe("assistant", f"{reactie} {vraag_tekst(S.uitdagingen[S.stap])}")
    else:
        score = score_tekst()
        uitslag = f"Je had er {score.replace('/', ' van de ')} goed. " if score else ""
        S.volgend = kies_volgend_artikel()
        tip = (f"Zin in meer? Lees dan eens het artikel: {S.volgend['titel']}. Klik hieronder op de knop."
               if S.volgend else "Kies gerust nog een artikel op de nieuwspagina.")
        voeg_toe("assistant", f"{reactie} Dat was de laatste vraag! {uitslag}"
                              f"Bedankt dat je meedeed en je mening met me deelde. {tip}")
        # Opslag uitgeschakeld totdat privacy is beoordeeld.
        S.fase = "klaar"


def kennis_antwoord(u, antwoord, goed, juist):
    noteer(u, antwoord, goed)
    voeg_toe("user", antwoord)
    reactie = random.choice(GOED) if goed else f"{random.choice(FOUT)} Het goede antwoord is: {juist}."
    volgende(f"{reactie} {u.get('uitleg', '')}".strip())


def mening_antwoord(u, tekst, keuze=None):
    """Controleert een getypt antwoord, laat de nieuwslezer er kort op reageren en gaat door."""
    opdracht = (
        f"Artikel:\n{S.artikel}\n\nDe nieuwslezer vroeg: {u['tekst']}\n"
        + (f"De jongere koos: {keuze}\n" if keuze else "")
        + f"De jongere zei: {tekst}\n\n"
        "Reageer kort en oprecht op wat de jongere zegt, in maximaal 25 woorden. Laat merken dat je het "
        "echt gehoord hebt. Geef geen oordeel en geen eigen mening, en stel geen vraag."
    )
    categorie, melding, resultaat = controleer_en_antwoord(tekst, "mening", lambda: veilig_llm(opdracht))
    if categorie != "ok":
        afwijzen(tekst, categorie, melding)
        return
    noteer(u, keuze or tekst, toelichting=tekst if keuze else "")
    voeg_toe("user", tekst)
    volgende(resultaat[0] if resultaat else random.choice(BEDANKT))

