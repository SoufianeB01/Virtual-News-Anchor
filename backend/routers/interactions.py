from fastapi import APIRouter
from schemas.interactions import InteractionRequest
from routers.chat import run_session, sessions
from services.session import S
from services.interaction_service import (
    start_spel,
    kennis_antwoord,
    mening_antwoord,
    reflectie_antwoord
)


router = APIRouter(prefix="/api/interactions")


def begin():
    if S.fase != "gesprek":
        raise ValueError("Start eerst een gesprek")

    S.feedback = None
    S.reflectie = None

    start_spel()


def antwoord(tekst):
    if S.fase != "spel":
        raise ValueError("Geen actieve opdracht")

    u = S.uitdagingen[S.stap]
    S.feedback = None

    # Verwerk eerst een eventuele toelichting op een mening.
    # De gebruiker zit nog steeds in dezelfde ronde.
    if S.get("reflectie"):
        reflectie_antwoord(u, tekst)
        return

    if u["soort"] == "meerkeuze":
        if tekst not in u["opties"]:
            raise ValueError("Kies een optie")

        juist = u["opties"][u["juist"]]
        goed = tekst == juist

        kennis_antwoord(u, tekst, goed, juist)

        S.feedback = "goed" if goed else "fout"

    elif u["soort"] == "waar_niet_waar":
        if tekst not in ("Waar", "Niet waar"):
            raise ValueError("Kies Waar of Niet waar")

        juist = "Waar" if u["waar"] else "Niet waar"
        goed = tekst == juist

        kennis_antwoord(u, tekst, goed, juist)

        S.feedback = "goed" if goed else "fout"

    elif u["soort"] == "stelling":
        if tekst not in ("Eens", "Oneens"):
            raise ValueError("Kies Eens of Oneens")

        mening_antwoord(u, tekst)

    else:
        mening_antwoord(u, tekst)


def extra(result):
    s = sessions[result["session_id"]]

    result["feedback"] = s.get("feedback")

    if s.fase == "spel":

        # Tijdens de reflectie tonen we een open vraag
        # in plaats van de oorspronkelijke antwoordknoppen.
        reflectie = s.get("reflectie")

        if reflectie:
            result["vraag"] = {
                "soort": "open",
                "tekst": reflectie["vraag"]
            }

            return result

        vraag = {
            k: v
            for k, v in s.uitdagingen[s.stap].items()
            if k not in ("juist", "waar", "uitleg")
        }

        if vraag["soort"] == "stelling":
            vraag["opties"] = ["Eens", "Oneens"]

        elif vraag["soort"] == "waar_niet_waar":
            vraag["opties"] = ["Waar", "Niet waar"]

        result["vraag"] = vraag

    return result


@router.post("/start")
async def start(request: InteractionRequest):
    return extra(
        await run_session(
            request.session_id,
            begin,
            instellingen=request
        )
    )


@router.post("/answer")
async def answer(request: InteractionRequest):
    return extra(
        await run_session(
            request.session_id,
            antwoord,
            request.answer,
            instellingen=request
        )
    )
