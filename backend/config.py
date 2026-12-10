from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

RSS_URL = "https://feeds.nos.nl/nosnieuwsalgemeen"


AANTAL_KEUZES = 3


AANTAL_IN_FEED = 15


MODELLEN = ["gemini-3.5-flash-lite", "gemini-3.8-flash", "gemini-3.1-flash-lite"]


TIMEOUT_SECONDEN = 20  # langer wachten heeft geen zin, dan liever het volgende model


STEMMEN = {
    "Colette": "nl-NL-ColetteNeural",
    "Maarten": "nl-NL-MaartenNeural",
    "Fenna": "nl-NL-FennaNeural",
    "Dena (Vlaams)": "nl-BE-DenaNeural",
    "Arnaud (Vlaams)": "nl-BE-ArnaudNeural",
}


TEMPO = {"Langzaam": "-15%", "Normaal": "-5%", "Snel": "+10%"}


# Welke stem Sam gebruikt. Zet er een # voor om te wisselen.
# "google": Google Cloud TTS (mooiste stem, Google-login nodig)
# "edge":   Microsoft Edge-stem (gratis, geen login nodig, handig voor testen)
# TTS = "google"
TTS = "edge"

EDGE_STEM = STEMMEN["Maarten"]


MAX_INVOER = 500  # maximaal aantal tekens voor een vraag of mening


MIN_ARTIKEL = 200


MAX_ARTIKEL = 15000


AANTAL_RONDES = 4


OPSLAG = Path(__file__).with_name("meningen.jsonl")
