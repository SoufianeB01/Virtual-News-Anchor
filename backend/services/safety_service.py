import re
import json
import time
from concurrent.futures import ThreadPoolExecutor
from google.genai import types
from config import MAX_INVOER, MODELLEN
from constants.safety import *
from prompts.safety_prompts import CONTROLE
from services.gemini_service import get_client
from services.session import S

def normaal(tekst):
    return re.sub(r"[^a-z0-9 ]", "", tekst.lower()).strip()


def snelle_check(tekst, soort):
    """Controles zonder AI. Geeft een categorie terug, of None als alles in orde lijkt."""
    t = tekst.strip()
    if len(t) < 2:
        return "leeg"
    if crisis_signaal(t):
        return "crisis"
    if len(t) > MAX_INVOER:
        return "te_lang"
    letters = re.sub(r"[^a-zA-ZÀ-ÿ]", "", t)
    if not letters or re.search(r"(.)\1{5,}", t) or not re.search(r"[aeiouyAEIOUY]", letters):
        return "onzin"
    if PERSOONLIJK_PATROON.search(t):
        return "persoonlijk"
    if soort == "vraag":
        eerdere = [normaal(b["tekst"]) for b in S.berichten if b["rol"] == "user"]
        if normaal(t) in eerdere:
            return "herhaling"
    return None


def ai_check(tekst, soort, titel, artikel, client=None):
    """Laat Gemini beoordelen of de tekst veilig en zinnig is. Bij een fout laten we de tekst door,
    de veiligheidsregels en filters van het hoofdmodel blijven dan nog gelden.
    Gebruikt geen st.session_state, zodat hij tegelijk met het antwoord kan draaien (in een thread)."""
    client = client or get_client()
    config = types.GenerateContentConfig(
        system_instruction=CONTROLE,
        response_mime_type="application/json",
        response_schema={
            "type": "OBJECT",
            "properties": {"categorie": {"type": "STRING", "enum": CATEGORIEEN}},
            "required": ["categorie"],
        },
        temperature=0,
    )
    opdracht = (
        f"Titel van het artikel: {titel or 'onbekend'}\n"
        f"Begin van het artikel: {artikel[:1500]}\n\n"
        f"Dit is een {'vraag over het artikel' if soort == 'vraag' else 'mening of antwoord van de jongere'}.\n"
        f"Tekst van de jongere: \"\"\"{tekst}\"\"\""
    )
    # Elk model twee keer proberen: Gemini is vaak even overbelast (429/503), en zonder deze controle
    # gaat een bericht ongezien door. Lukt het helemaal niet, dan vangen de woordcontrole en het
    # antwoord zelf (zie controleer_en_antwoord) noodsignalen nog op.
    for model in MODELLEN:
        for poging in range(1, 3):
            try:
                antwoord = client.models.generate_content(model=model, contents=opdracht, config=config)
                categorie = json.loads(antwoord.text or "{}").get("categorie", "ok")
                return categorie if categorie in CATEGORIEEN else "ok"
            except Exception as e:
                if "404" in str(e) or "400" in str(e):
                    break  # dit model bestaat niet, volgende model
                time.sleep(0.7 * poging)
    print("Let op: de AI-veiligheidscontrole lukte niet, alleen de woordcontrole is gebruikt.")
    return "ok"


def afwijzingstekst(categorie, soort):
    if soort != "vraag" and categorie in AFWIJZING_MENING:
        return AFWIJZING_MENING[categorie]
    return AFWIJZING.get(categorie, AFWIJZING["off_topic"])


def controleer(tekst, soort="vraag"):
    """Geeft (categorie, afwijzingstekst) terug. Categorie 'ok' betekent: doorgaan."""
    categorie = snelle_check(tekst, soort) or ai_check(tekst, soort, S.titel, S.artikel)
    if categorie == "ok":
        return "ok", None
    return categorie, afwijzingstekst(categorie, soort)


def controleer_en_antwoord(tekst, soort, maak_antwoord):
    """Zoals controleer(), maar de AI-check en het antwoord maken lopen tegelijk. Dat scheelt
    een hele Gemini-ronde wachten. Wordt de tekst afgekeurd, dan gooien we het antwoord weg
    en krijgt de jongere het nooit te zien.
    Geeft (categorie, afwijzingstekst, resultaat van maak_antwoord) terug."""
    snel = snelle_check(tekst, soort)
    if snel:
        return snel, afwijzingstekst(snel, soort), None
    with ThreadPoolExecutor(max_workers=1) as pool:
        check = pool.submit(ai_check, tekst, soort, S.titel, S.artikel, get_client())
        resultaat = maak_antwoord()
        categorie = check.result()
    if categorie != "ok":
        return categorie, afwijzingstekst(categorie, soort), None
    # Laatste vangnet: verwijst het antwoord zelf naar hulp, dan zag Sam een noodsignaal dat het filter
    # miste. Toon dan de vaste hulptekst, zodat de telefoonnummers altijd kloppen.
    if resultaat and HULP_IN_ANTWOORD.search(resultaat[0] or ""):
        return "crisis", HULP_TEKST, None
    return "ok", None, resultaat


def anoniem(tekst):
    return PERSOONLIJK_PATROON.sub("[verwijderd]", tekst)

