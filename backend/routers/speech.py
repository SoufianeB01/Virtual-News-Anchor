import logging

import edge_tts
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from starlette.concurrency import iterate_in_threadpool
from config import TTS, EDGE_STEM
from services.speech_service import spreektekst


router = APIRouter()
logger = logging.getLogger(__name__)


@router.websocket("/ws/speech")
async def speech_websocket(websocket: WebSocket):
    await websocket.accept()

    try:
        data = await websocket.receive_json()
        tekst = data.get("tekst", "")

        if not isinstance(tekst, str) or not tekst.strip():
            await websocket.send_json({
                "type": "error",
                "message": "Geen tekst ontvangen."
            })
            return

        if len(tekst) > 5000:
            await websocket.send_json({
                "type": "error",
                "message": "Tekst is te lang."
            })
            return

        if TTS == "edge":
            await stream_edge(websocket, tekst)
        else:
            await stream_google(websocket, tekst)

        await websocket.send_json({
            "type": "end"
        })

    except WebSocketDisconnect:
        print("[Speech] Verbinding verbroken.")

    except Exception:
        logger.exception("TTS streaming mislukt (%s)", TTS)

        try:
            await websocket.send_json({
                "type": "error",
                "message": "Spraakgeneratie mislukt."
            })
        except Exception:
            pass

    finally:
        try:
            await websocket.close()
        except Exception:
            pass


async def stream_google(websocket: WebSocket, tekst: str):
    """Google Cloud TTS: losse PCM-fragmenten, direct afspeelbaar."""
    # Pas hier importeren, zodat de edge-stem werkt zonder Google-login.
    from services.google_speech_service import stream_audio

    await websocket.send_json({
        "type": "start",
        "format": "pcm",
        "sample_rate": 24000,
        "channels": 1,
        "encoding": "pcm_s16le"
    })

    async for fragment in iterate_in_threadpool(
        stream_audio([tekst])
    ):
        await websocket.send_bytes(fragment)


async def stream_edge(websocket: WebSocket, tekst: str):
    """Edge-stem: mp3-fragmenten, de avatar speelt ze af als alles binnen is."""
    await websocket.send_json({
        "type": "start",
        "format": "mp3"
    })

    communicate = edge_tts.Communicate(
        spreektekst(tekst),
        EDGE_STEM,
        rate="+0%"  # Microsoft weigert op dit moment langzamere tempo's
    )

    async for stuk in communicate.stream():
        if stuk["type"] == "audio":
            await websocket.send_bytes(stuk["data"])
