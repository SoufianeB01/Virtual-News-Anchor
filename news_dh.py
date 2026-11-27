# DEPRECATED: dit script wordt niet meer onderhouden. Gebruik nieuws_app.py (zie README.md).

import asyncio
import html
import re
import sys
import time

import edge_tts
import feedparser
from google import genai
from google.genai import types

# Instellingen die je makkelijk kunt aanpassen
RSS_URL = "https://feeds.nos.nl/nosnieuwsalgemeen"
AANTAL_BERICHTEN = 3
# Het eerste model wordt als eerste geprobeerd. Zet een tweede (kleiner) model
# erachter als reserve voor als het eerste te druk is, bijvoorbeeld:
MODELLEN = ["gemini-3.5-flash-lite", "gemini-3.8-flash", "gemini-3.1-flash-lite"]
TIMEOUT_SECONDEN = 30  # na zoveel seconden zonder antwoord geeft hij het op en probeert opnieuw
STEM = "nl-NL-ColetteNeural" 
SCRIPT_BESTAND = "script.txt"
AUDIO_BESTAND = "bulletin.mp3"

PROMPT = """Je bent een digitale nieuwslezer voor jongeren van 15 tot 17 jaar.
Schrijf een kort nieuwsbulletin dat hardop voorgelezen wordt.

Regels:
- Gebruik alleen informatie uit de berichten hieronder. Verzin niets.
- Korte zinnen, gewone spreektaal, geen moeilijke woorden of jargon.
- Blijf neutraal en rustig, geen mening en geen sensatie.
- Begin met een korte begroeting en sluit af met een korte afsluiting.
- Totaal ongeveer 150 woorden, dus ongeveer een minuut spreektijd.
- Schrijf alleen de gesproken tekst. Geen opmaak, geen sterretjes, geen koppen, geen emoji, geen haakjes.

Berichten:
{berichten}
"""


def schoon(tekst):
    """Haalt HTML tags weg uit de RSS samenvatting."""
    tekst = re.sub(r"<[^>]+>", " ", tekst)
    tekst = html.unescape(tekst)
    return re.sub(r"\s+", " ", tekst).strip()


def haal_nieuws(aantal):
    feed = feedparser.parse(RSS_URL)
    berichten = []
    for entry in feed.entries[:aantal]:
        berichten.append(
            {
                "titel": entry.get("title", ""),
                "tekst": schoon(entry.get("summary", "")),
            }
        )
    return berichten


def toon_modellen():
    """Print de modellen die jouw key kan gebruiken. Draai: python news_dh.py modellen"""
    client = genai.Client()
    for m in client.models.list():
        acties = getattr(m, "supported_actions", None) or []
        if "generateContent" in acties:
            print(m.name)


def maak_script(berichten):
    # De client leest automatisch de omgevingsvariabele GEMINI_API_KEY
    client = genai.Client(
        http_options=types.HttpOptions(timeout=TIMEOUT_SECONDEN * 1000)
    )
    tekst = "\n\n".join(
        f"Bericht {i + 1}\nTitel: {b['titel']}\nInhoud: {b['tekst']}"
        for i, b in enumerate(berichten)
    )
    prompt = PROMPT.format(berichten=tekst)

    laatste_fout = None
    for model in MODELLEN:
        model = model.strip().removeprefix("models/")
        for poging in range(1, 4):
            try:
                print(f"Model {model}, poging {poging}...")
                antwoord = client.models.generate_content(
                    model=model,
                    contents=prompt,
                )
                return antwoord.text.strip()
            except Exception as e:
                laatste_fout = e
                melding = str(e)
                if "404" in melding or "400" in melding:
                    print(f"Model '{model}' bestaat niet of de naam klopt niet.")
                    break  # ga naar het volgende model
                tijdelijk = (
                    "503" in melding
                    or "429" in melding
                    or "UNAVAILABLE" in melding
                    or "timeout" in melding.lower()
                    or "timed out" in melding.lower()
                )
                if not tijdelijk:
                    raise
                wacht = 5 * poging
                print(f"Model is druk, wacht {wacht} seconden...")
                time.sleep(wacht)
        print(f"{model} lukt niet, volgende model proberen...")
    raise laatste_fout


async def maak_audio(tekst, bestand):
    communicate = edge_tts.Communicate(tekst, STEM)
    await communicate.save(bestand)


def main():
    if "modellen" in sys.argv:
        toon_modellen()
        return

    print("Nieuws ophalen...")
    berichten = haal_nieuws(AANTAL_BERICHTEN)
    for b in berichten:
        print("  ", b["titel"])

    print("Script laten schrijven door Gemini...")
    script = maak_script(berichten)
    with open(SCRIPT_BESTAND, "w", encoding="utf-8") as f:
        f.write(script)
    print(script)

    print("Spraak maken...")
    asyncio.run(maak_audio(script, AUDIO_BESTAND))
    print(f"Klaar. Bestanden: {SCRIPT_BESTAND} en {AUDIO_BESTAND}")


if __name__ == "__main__":
    main()
