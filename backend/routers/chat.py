import asyncio
import uuid
from fastapi import APIRouter, HTTPException
from schemas.chat import StartRequest, ChatRequest
from services.session import Session, current, init
from services.chat_service import start, verwerk_bericht, volgende_vraag
from services.news_service import haal_nieuws, haal_artikel_op

router = APIRouter(prefix="/api/chat")

sessions = {}
locks = {}


def snapshot(session_id):
    s = sessions[session_id]

    return {
        "session_id": session_id,
        "fase": s.fase,
        "titel": s.titel,
        "bron": s.bron,
        "suggestie": s.get("suggestie"),
        "volgend_artikel": s.get("volgend"),
        "berichten": s.berichten
    }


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
            # Bij een storing kan ook de veiligheidscontrole mislukt zijn.
            raise HTTPException(
                503,
                "Sam kan nu even niet antwoorden, probeer het zo nog eens. "
                # "Zit je ergens mee? Praat gratis en anoniem met de "
                # "Kindertelefoon (0800 0432) of 113 (0800 0113)."
            ) from e

        finally:
            current.reset(token)


@router.post("/start")
async def start_chat(request: StartRequest):
    tekst, titel, bron = request.tekst, request.titel, "geplakt"

    if request.link:
        feed = await asyncio.to_thread(haal_nieuws)

        if request.link not in {i["link"] for i in feed}:
            raise HTTPException(400, "Kies een artikel uit de NOS-feed")

        gevonden = await asyncio.to_thread(
            haal_artikel_op, request.link
        )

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
        result = await run_session(
            sid, start, tekst, titel, bron,
            instellingen=request
        )

        if result["fase"] != "gesprek":
            raise HTTPException(503, "Samenvatting mislukt")

        return result

    except Exception:
        sessions.pop(sid, None)
        locks.pop(sid, None)
        raise


@router.post("/message")
async def message(request: ChatRequest):
    return await run_session(
        request.session_id,
        verwerk_bericht,
        request.message,
        instellingen=request
    )


@router.post("/suggestion")
async def suggestion(request: ChatRequest):
    return await run_session(
        request.session_id,
        volgende_vraag
    )
