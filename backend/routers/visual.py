import asyncio
import re
from fastapi import APIRouter, HTTPException
from schemas.visual import VisualRequest
from routers.chat import sessions
from services.visual_service import bepaal_visual
from services.gemini_service import GEEN_ANTWOORD


router = APIRouter(prefix="/api/visual")


def is_beeldvraag(vraag):
    """Herken vragen waarbij de gebruiker iets wil zien."""

    vraag = vraag.casefold().strip()

    patronen = [
        r"\bhoe ziet\b.*\beruit\b",
        r"\bhoe zien\b.*\beruit\b",
        r"\bhoe ziet\b.*\ber uit\b",
        r"\bhoe zien\b.*\ber uit\b",
        r"\bhoe ziet\b.*\bdan uit\b",
        r"\blaat\b.*\bzien\b",
        r"\btoon\b.*\b(afbeelding|foto|plaatje)\b",
        r"\b(afbeelding|foto|plaatje)\b.*\b(van|zien)\b",
        r"\bhoe groot\b",
        r"\bhoe klein\b"
    ]

    return any(
        re.search(patroon, vraag)
        for patroon in patronen
    )


@router.post("/select")
async def select_visual(request: VisualRequest):
    """Selecteer optioneel beeldmateriaal bij een antwoord van Sam."""

    session = sessions.get(request.session_id)

    if session is None:
        raise HTTPException(404, "Onbekende sessie")

    leeg_resultaat = {
        "spraak_id": request.spraak_id,
        "visual": None
    }

    # Geen afbeeldingen tijdens interactieve opdrachten.
    if session.fase != "gesprek":
        return leeg_resultaat

    bericht = next(
        (
            b for b in reversed(session.berichten)
            if b.get("rol") == "assistant"
        ),
        None
    )

    # Selecteer uitsluitend beeldmateriaal bij het laatste antwoord.
    if not bericht or bericht.get("spraak_id") != request.spraak_id:
        return leeg_resultaat

    tekst = bericht.get("tekst", "").strip()
    titel = session.titel
    artikel = session.get("artikel", "")

    if not tekst or tekst == GEEN_ANTWOORD:
        return leeg_resultaat

    # Zoek het gebruikersbericht dat bij dit antwoord hoort.
    gebruikersvraag = ""
    antwoord_gevonden = False

    for b in reversed(session.berichten):
        if not antwoord_gevonden:
            if (
                b.get("rol") == "assistant"
                and b.get("spraak_id") == request.spraak_id
            ):
                antwoord_gevonden = True

            continue

        if b.get("rol") == "user":
            gebruikersvraag = b.get("tekst", "")
            break

        if b.get("rol") == "assistant":
            break

    beeldvraag = is_beeldvraag(gebruikersvraag)

    print(
        f"[Visual] Start selectie | "
        f"Spraak-ID: {request.spraak_id} | "
        f"Expliciete beeldvraag: {beeldvraag}"
    )

    try:
        # Voer de selectie buiten de eventloop uit.
        # De chat en spraak hoeven hier niet op te wachten.
        visual = await asyncio.wait_for(
            asyncio.to_thread(
                bepaal_visual,
                titel,
                tekst,
                artikel,
                beeldvraag
            ),
            timeout=20
        )

    except asyncio.TimeoutError:
        print("[Visual] Maximale wachttijd bereikt")
        return leeg_resultaat

    except Exception as error:
        print(f"[Visual] Ophalen mislukt: {error}")
        return leeg_resultaat

    # Controleer opnieuw of het antwoord nog actueel is.
    session = sessions.get(request.session_id)

    if session is None or session.fase != "gesprek":
        return leeg_resultaat

    laatste_bericht = next(
        (
            b for b in reversed(session.berichten)
            if b.get("rol") == "assistant"
        ),
        None
    )

    if (
        not laatste_bericht
        or laatste_bericht.get("spraak_id") != request.spraak_id
    ):
        print("[Visual] Verouderd resultaat genegeerd")
        return leeg_resultaat

    print(
        f"[Visual] Resultaat naar frontend: "
        f"{'Afbeelding' if visual else 'Geen afbeelding'}"
    )

    return {
        "spraak_id": request.spraak_id,
        "visual": visual
    }
