# Nieuwslezer

Een digitale nieuwslezer voor jongeren van 15 tot 17 jaar, gemaakt voor de minor bij Fontys.
De app haalt nieuws op van de NOS, vat een artikel kort samen met Google Gemini en laat een
3D-avatar het voorlezen met een Nederlandse stem en lipsync. Daarna kan de leerling vragen
stellen over het artikel en een spel spelen met quizvragen, stellingen en meningsvragen.

## Functies

- Kies een artikel uit de NOS RSS-feed, of gebruik een eigen link of geplakte tekst
- Korte uitleg en antwoorden op vragen door Gemini, alleen op basis van het artikel
  (optioneel mag de nieuwslezer op internet zoeken via DuckDuckGo)
- Voorlezen met Microsoft Edge TTS, keuze uit Nederlandse en Vlaamse stemmen en spreeksnelheid
- 3D-avatar met [TalkingHead](https://github.com/met4citizen/TalkingHead) en een eigen
  Nederlandse lipsync-module ([lipsync_nl.mjs](lipsync_nl.mjs))
- Controle op ongepaste of off-topic invoer, met hulpteksten bij zorgwekkende berichten
- Spel met een score; antwoorden worden anoniem opgeslagen in `meningen.jsonl`

## Bestanden

| Bestand | Wat het is |
|---|---|
| `nieuws_app.py` | De Streamlit-app. Dit is het hoofdprogramma. |
| `lipsync_nl.mjs` | Nederlandse lipsync-regels voor TalkingHead (woorden naar mondvormen) |
| `static/nieuws.glb` | De avatar (3D-model met ARKit- en Oculus-viseme blendshapes) |
| `.streamlit/config.toml` | Zet static serving aan, zodat de avatar geladen kan worden |
| `requirements.txt` | Python-pakketten |
| `news_dh.py` | **Deprecated**, zie hieronder |

## Installatie

Je hebt Python 3.10 of nieuwer nodig en een Gemini API key
(gratis aan te maken via [Google AI Studio](https://aistudio.google.com/apikey)).

```bash
pip install -r requirements.txt
```

Zet de API key als omgevingsvariabele:

```powershell
# Windows PowerShell
$env:GEMINI_API_KEY = "jouw-key"
```

```bash
# macOS / Linux
export GEMINI_API_KEY="jouw-key"
```

## Starten

```bash
streamlit run nieuws_app.py
```

De app opent in de browser op http://localhost:8501.

## Instellingen

Bovenaan `nieuws_app.py` staan instellingen die je makkelijk kunt aanpassen, zoals:

- `RSS_URL`: de nieuwsfeed
- `MODELLEN`: de Gemini-modellen, in volgorde van voorkeur (het volgende is reserve)
- `STEMMEN` en `TEMPO`: stemmen en spreeksnelheden
- `AVATAR_URL`, `AVATAR_LICHAAM`, `MOND_STERKTE`: de avatar en hoe ver de mond opengaat

## Deprecated: `news_dh.py`

> ⚠️ **`news_dh.py` is deprecated en wordt niet meer onderhouden.**
> Gebruik `nieuws_app.py`.

`news_dh.py` was het eerste prototype: een los script dat drie NOS-berichten ophaalt, er een
bulletin van laat schrijven door Gemini en dat opslaat als `script.txt` en `bulletin.mp3`.
Alles wat het deed zit nu in `nieuws_app.py`, met avatar, vragen en het spel erbij.
Het bestand blijft alleen in de repo staan ter referentie.

## Privacy

De antwoorden van leerlingen worden anoniem opgeslagen in `meningen.jsonl`. Dit bestand staat
in `.gitignore` en wordt dus niet naar GitHub geüpload. Zet nooit je API key in de code.

## Let op

De nieuwslezer is een AI en kan fouten maken. De app laat dit ook zien aan de gebruiker.

## Credits

- [TalkingHead](https://github.com/met4citizen/TalkingHead) door met4citizen (MIT-licentie)
- [three.js](https://threejs.org/)
- Nieuws: [NOS](https://nos.nl)
- Stemmen: Microsoft Edge TTS via [edge-tts](https://github.com/rany2/edge-tts)
