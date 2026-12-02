import asyncio
import re
import time
import edge_tts
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from config import STEMMEN, TEMPO
from constants.pronunciation import UITSPRAAK
from services.session import S

def spreektekst(tekst):
    """Maakt tekst klaar om voor te lezen: afkortingen en tekens uitschrijven."""
    for patroon, vervanging in UITSPRAAK:
        tekst = re.sub(patroon, vervanging, tekst)
    return tekst.strip(" ,")


async def _tts(tekst, stem, tempo):
    """Geeft (mp3 bytes, woorden) terug. Woorden zijn (woord, start in ms, duur in ms) voor de lipsync."""
    communicate = edge_tts.Communicate(tekst, stem, rate=tempo, boundary="WordBoundary")
    data = b""
    woorden = []
    async for stuk in communicate.stream():
        if stuk["type"] == "audio":
            data += stuk["data"]
        elif stuk["type"] == "WordBoundary":
            # edge-tts geeft tijden in eenheden van 100 nanoseconden
            woorden.append((stuk["text"], stuk["offset"] / 10000, stuk["duration"] / 10000))
    return data, woorden


@lru_cache(maxsize=200)
def tts_audio(tekst, stem, tempo):
    """Maakt de audio en onthoudt hem, zodat dezelfde zin niet opnieuw gemaakt hoeft te worden."""
    for poging in range(2):
        try:
            data, woorden = asyncio.run(_tts(tekst, stem, tempo))
            if data:
                return data, woorden
        except Exception:
            time.sleep(1)
    raise RuntimeError("TTS mislukt")


def maak_audio(tekst):
    """Geeft (audio, woorden) terug, of (None, []) als er geen stem is."""
    if not S.stem_aan:
        return None, []
    try:
        return tts_audio(spreektekst(tekst), STEMMEN[S.stem], TEMPO[S.tempo])
    except Exception:
        print("De stem maken lukte niet, je ziet alleen tekst.")
        return None, []


# De stem van Microsoft is soms net zo traag als het voorlezen zelf. Daarom maken we de stem op de
# achtergrond, zodat de tekst meteen in beeld staat. Hooguit twee tegelijk: bij meer verzoeken
# tegelijk weigert de dienst soms (rate limiting).
_stemmen_maker = ThreadPoolExecutor(max_workers=2, thread_name_prefix="stem")


def start_audio(tekst):
    """Start de stem op de achtergrond. Geeft een Future met (audio, woorden) terug, of None als de stem uit staat."""
    if not S.stem_aan:
        return None
    return _stemmen_maker.submit(tts_audio, spreektekst(tekst), STEMMEN[S.stem], TEMPO[S.tempo])
