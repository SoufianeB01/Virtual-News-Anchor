import asyncio
import base64
import uuid
from fastapi import APIRouter, HTTPException
from schemas.chat import StartRequest, ChatRequest
from services.session import Session, current, init
from services.chat_service import start, verwerk_bericht, volgende_vraag
from services.news_service import haal_nieuws, haal_artikel_op
router = APIRouter(prefix="/api/chat")
sessions = {}
locks = {}
def audio_klaar(s, bericht):
    """Zet de stem in het bericht als die op de achtergrond klaar is. Geeft True als er nog gewacht wordt."""
    taak = s.get("audio_taken", {}).get(bericht["spraak_id"])
    if not taak or bericht["audio"]:
        return False
    if not taak.done():
        return True
    try:
        bericht["audio"], bericht["woorden"] = taak.result()
    except Exception:
        print("De stem maken lukte niet, je ziet alleen tekst.")
    s["audio_taken"].pop(bericht["spraak_id"], None)
    return False
def bericht_json(s, b):
    bezig = audio_klaar(s, b)
    return {**b, "audio": base64.b64encode(b["audio"]).decode() if b["audio"] else None, "audio_bezig": bezig}
def snapshot(session_id):
    s = sessions[session_id]
    return {"session_id": session_id, "fase": s.fase, "titel": s.titel, "bron": s.bron,
            "suggestie": s.get("suggestie"), "volgend_artikel": s.get("volgend"),
            "berichten": [bericht_json(s, b) for b in s.berichten]}
async def run_session(session_id, fn, *args, instellingen=None):
    if session_id not in sessions:
        raise HTTPException(404, "Onbekende sessie")
    async with locks[session_id]:
        token = current.set(sessions[session_id])
        try:
            if instellingen is not None:
                for naam in ("stem_aan", "stem", "tempo"):
                    waarde = getattr(instellingen, naam)
                    if waarde is not None:
                        sessions[session_id][naam] = waarde
            await asyncio.to_thread(fn, *args)
            return snapshot(session_id)
        except ValueError as e:
            raise HTTPException(400, str(e)) from e
        except RuntimeError as e:
            # Bij een storing kan ook de veiligheidscontrole mislukt zijn. Daarom staat de hulp er altijd bij.
            raise HTTPException(503, "Sam kan nu even niet antwoorden, probeer het zo nog eens. Zit je ergens mee? "
                                     "Praat gratis en anoniem met de Kindertelefoon (0800 0432) of 113 (0800 0113).") from e
        finally:
            current.reset(token)
@router.post("/start")
async def start_chat(request: StartRequest):
    tekst, titel, bron = request.tekst, request.titel, "geplakt"
    if request.link:
        feed = await asyncio.to_thread(haal_nieuws)
        if request.link not in {i["link"] for i in feed}:
            raise HTTPException(400, "Kies een artikel uit de NOS-feed")
        gevonden = await asyncio.to_thread(haal_artikel_op, request.link)
        if not gevonden:
            raise HTTPException(503, "Artikel ophalen mislukt")
        titel, tekst = gevonden
        bron = request.link
    if not tekst:
        raise HTTPException(400, "Artikel ontbreekt")
    sid = uuid.uuid4().hex
    sessions[sid] = Session()
    locks[sid] = asyncio.Lock()
    token = current.set(sessions[sid])
    try:
        init()
        sessions[sid].stem_aan = request.stem_aan
        sessions[sid].zoeken = request.zoeken
    finally:
        current.reset(token)
    try:
        result = await run_session(sid, start, tekst, titel, bron, instellingen=request)
        if result["fase"] != "gesprek":
            raise HTTPException(503, "Samenvatting mislukt")
        return result
    except Exception:
        sessions.pop(sid, None)
        locks.pop(sid, None)
        raise
@router.post("/message")
async def message(request: ChatRequest):
    return await run_session(request.session_id, verwerk_bericht, request.message, instellingen=request)

@router.get("/audio/{session_id}/{spraak_id}")
async def audio(session_id: str, spraak_id: int):
    """Wacht tot de stem van één bericht klaar is en geeft die terug."""
    s = sessions.get(session_id)
    bericht = next((b for b in s.berichten if b["spraak_id"] == spraak_id), None) if s else None
    if not bericht:
        raise HTTPException(404, "Onbekend bericht")
    taak = s.get("audio_taken", {}).get(spraak_id)
    if taak:
        try:
            await asyncio.wait_for(asyncio.shield(asyncio.wrap_future(taak)), 90)
        except Exception:
            pass  # fout of te lang: audio_klaar() handelt het af
    bezig = audio_klaar(s, bericht)
    if bezig or not bericht["audio"]:
        raise HTTPException(503 if bezig else 404, "Geen stem beschikbaar")
    return {"audio": base64.b64encode(bericht["audio"]).decode(), "woorden": bericht["woorden"]}

@router.post("/suggestion")
async def suggestion(request: ChatRequest):
    return await run_session(request.session_id, volgende_vraag)
