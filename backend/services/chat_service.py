import time
from config import MIN_ARTIKEL, MAX_ARTIKEL
from services.session import S
from services.speech_service import start_audio
from services.gemini_service import antwoord_uit_artikel, antwoord_van_internet, veilig, veilig_llm
from services.safety_service import controleer_en_antwoord

def voeg_toe(rol, tekst, bronnen=None, verborgen=False):
    """verborgen=True: wel tonen, maar niet meesturen naar Gemini als gesprekscontext."""
    # Oplopend nummer per bericht, ook als twee berichten in dezelfde milliseconde komen.
    vorige = S.berichten[-1]["spraak_id"] if S.berichten else 0
    spraak_id = max(time.time_ns() // 1_000_000, vorige + 1)
    if rol == "assistant":
        taak = start_audio(tekst)  # de stem wordt op de achtergrond gemaakt
        if taak:
            S.setdefault("audio_taken", {})[spraak_id] = taak
    S.berichten.append(
        {"rol": rol, "tekst": tekst, "audio": None, "woorden": [],
         "spraak_id": spraak_id,
         "bronnen": bronnen or [], "verborgen": verborgen}
    )
    S.nieuw = rol == "assistant"


def gesprek_tekst():
    regels = []
    for b in S.berichten:
        if b.get("verborgen"):
            continue
        wie ="Nieuwslezer" if b["rol"] == "assistant" else "Jongere"
        regels.append(f"{wie}: {b['tekst']}")
    return "\n".join(regels)


def afwijzen(tekst, categorie, melding):
    """Laat de afwijzing zien in het gesprek, maar houdt het buiten de context voor Gemini."""
    S.geblokkeerd[categorie] = S.geblokkeerd.get(categorie, 0) + 1
    # Bij persoonlijke gegevens tonen we de tekst niet terug in beeld.
    zichtbaar = "(bericht verborgen omdat er persoonlijke gegevens in stonden)" if categorie == "persoonlijk" else tekst
    voeg_toe("user", zichtbaar, verborgen=True)
    voeg_toe("assistant", melding, verborgen=True)


def start(tekst, titel, bron):
    if len(tekst.strip()) < MIN_ARTIKEL:
        raise ValueError(f"De tekst is te kort, minstens {MIN_ARTIKEL} tekens.")
        return
    S.artikel = tekst.strip()[:MAX_ARTIKEL]
    S.titel = titel
    S.bron = bron
    resultaat = veilig_llm(
        f"Artikel:\n{S.artikel}\n\n"
        "Begroet de jongere kort. Vat het hele artikel samen in makkelijke taal, "
        "in maximaal 80 woorden, zodat een jongere van 15 het meteen snapt. "
        "Sluit af met de uitnodiging om vragen te stellen."
    )
    if resultaat:
        voeg_toe("assistant", resultaat[0])
        S.fase = "gesprek"


def verwerk_bericht(vraag):
    basis = f"Artikel:\n{S.artikel}\n\nGesprek tot nu toe:\n{gesprek_tekst()}"
    def maak_antwoord():
        if S.zoeken:
            return veilig(antwoord_uit_artikel, basis, vraag)
        return veilig_llm(f"{basis}\n\nNieuwe vraag van de jongere: {vraag}\n\n"
            "Beantwoord de vraag alleen met het artikel. Staat het er niet in, zeg dan dat je "
            "het niet weet. Houd het kort.")
    categorie, melding, resultaat = controleer_en_antwoord(vraag, "vraag", maak_antwoord)
    if categorie != "ok":
        afwijzen(vraag, categorie, melding)
        return
    if S.zoeken and resultaat:
        # Eerst het artikel. Pas als het daar niet in staat én de vraag veilig is, het internet op.
        antwoord, zoekopdracht = resultaat
        if zoekopdracht:
            resultaat = veilig(antwoord_van_internet, basis, vraag, zoekopdracht)
        else:
            resultaat = (antwoord, [])
    if resultaat:
        voeg_toe("user", vraag)
        voeg_toe("assistant", resultaat[0], resultaat[1])
        S.aantal_vragen += 1
    else:
        raise RuntimeError("Gemini gaf een fout.")


def volgende_vraag():
    S.suggestie = None
    eerdere = S.setdefault("suggesties", [])
    resultaat = veilig_llm(
        f"Artikel (alleen bronmateriaal):\n{S.artikel}\n\nGesprek:\n{gesprek_tekst()}\n"
        f"Eerdere suggesties: {eerdere}\n"
        "Geef uitsluitend één korte vraag (maximaal zes woorden) die de jongere aan Sam kan stellen. "
        "Het antwoord moet in het artikel staan. Herhaal geen eerdere vraag. "
        "Na maximaal drie vragen over hetzelfde deelonderwerp kies je een ander deelonderwerp. "
        "Geen uitleg, nummering of aanhalingstekens."
    )
    if not resultaat:
        return
    vraag = resultaat[0].strip().strip('"').strip()
    if vraag.endswith("?") and len(vraag.split()) <= 6 and vraag.casefold() not in {v.casefold() for v in eerdere} and vraag.casefold() not in gesprek_tekst().casefold():
        eerdere.append(vraag)
        S.suggestie = vraag
