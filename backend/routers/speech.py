import logging

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from starlette.concurrency import iterate_in_threadpool
from services.google_speech_service import stream_audio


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

        await websocket.send_json({
            "type": "start",
            "sample_rate": 24000,
            "channels": 1,
            "encoding": "pcm_s16le"
        })

        async for fragment in iterate_in_threadpool(
            stream_audio([tekst])
        ):
            await websocket.send_bytes(fragment)

        await websocket.send_json({
            "type": "end"
        })

    except WebSocketDisconnect:
        print("[Speech] Verbinding verbroken.")

    except Exception:
        logger.exception("Google TTS streaming mislukt")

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
