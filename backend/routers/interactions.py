from fastapi import APIRouter
from schemas.interactions import InteractionRequest
from routers.chat import run_session, sessions
from services.session import S
from services.interaction_service import start_spel, kennis_antwoord, mening_antwoord
router = APIRouter(prefix="/api/interactions")
def begin():
    if S.fase != "gesprek": raise ValueError("Start eerst een gesprek")
    start_spel()
def antwoord(tekst):
    if S.fase != "spel": raise ValueError("Geen actieve opdracht")
    u = S.uitdagingen[S.stap]
    if u["soort"] == "meerkeuze":
        if tekst not in u["opties"]: raise ValueError("Kies een optie")
        juist = u["opties"][u["juist"]]
        kennis_antwoord(u, tekst, tekst == juist, juist)
    elif u["soort"] == "waar_niet_waar":
        if tekst not in ("Waar", "Niet waar"): raise ValueError("Kies Waar of Niet waar")
        juist = "Waar" if u["waar"] else "Niet waar"
        kennis_antwoord(u, tekst, tekst == juist, juist)
    else:
        mening_antwoord(u, tekst)
def extra(result):
    s = sessions[result["session_id"]]
    if s.fase == "spel":
        result["vraag"] = {k:v for k,v in s.uitdagingen[s.stap].items() if k not in ("juist", "waar", "uitleg")}
    return result
@router.post("/start")
async def start(request: InteractionRequest):
    return extra(await run_session(request.session_id, begin, instellingen=request))
@router.post("/answer")
async def answer(request: InteractionRequest):
    return extra(await run_session(request.session_id, antwoord, request.answer, instellingen=request))
