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
  Nederlandse lipsync-module (`lipsync_nl.mjs`)
- Controle op ongepaste of off-topic invoer, met hulpteksten bij zorgwekkende berichten
- Spel met een score; lokale opslag is voorlopig uitgeschakeld

## Bestanden

- `backend/main.py`: FastAPI entry point
- `backend/services/`: bestaande Python-logica
- `backend/config.py`, `backend/prompts/`, `backend/constants/`: instellingen, prompts en vaste gegevens
- `frontend/`: React-frontend met TypeScript
- `.env.example`: voorbeeldbestand voor omgevingsvariabelen
- `.env`: lokale omgevingsvariabelen en API-key

## Installatie en starten

### 1. Vereisten

Zorg dat de volgende software is geïnstalleerd:

- [Python 3.12](https://www.python.org/downloads/) (getest met Python 3.12.10)
- [Node.js](https://nodejs.org/) (22.12 of nieuwer, bij voorkeur een ondersteunde LTS-versie)
- [Git](https://git-scm.com/downloads)
- Een Gemini API-key ([Google AI Studio](https://aistudio.google.com/apikey))

Controleer de geïnstalleerde versies:

```powershell
py -3.12 --version
node -v
npm -v
git --version
```

De onderstaande instructies zijn bedoeld voor Windows met PowerShell.

### 2. Project configureren

Clone de repository en open de projectmap in een editor, bijvoorbeeld Visual Studio Code.

Voer vanuit de root van het project uit:

```powershell
Copy-Item .env.example .env
```

Open het `.env`-bestand in de root en vul je Gemini API-key in:

```env
GEMINI_API_KEY=jouw_api_key
```

Deel je API-key niet en commit het `.env`-bestand niet naar Git.

### 3. Backend installeren

Voer vanuit de root van het project uit:

```powershell
cd backend
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Controleer of alle dependencies correct zijn geïnstalleerd:

```powershell
python -m pip check
```

### 4. Backend starten

Voer vanuit de `backend`-map met de geactiveerde virtuele omgeving uit:

```powershell
python -m uvicorn main:app --reload
```

De backend is beschikbaar op:

- API: http://localhost:8000
- Swagger: http://localhost:8000/docs
- Health check: http://localhost:8000/health

Laat deze terminal openstaan terwijl je de frontend start.

### 5. Frontend installeren

Open een tweede terminal vanuit de root van het project:

```powershell
cd frontend
npm install
```

### 6. Frontend starten

Voer vanuit de `frontend`-map uit:

```powershell
npm run dev
```

De frontend is standaard beschikbaar op:

http://localhost:5173

Om de applicatie te gebruiken moeten zowel de backend als de frontend draaien.

### 7. Project opnieuw starten

Na de eerste installatie hoeven de dependencies niet opnieuw geïnstalleerd te worden, tenzij deze zijn gewijzigd.

**Backend (terminal 1, vanuit de root):**

```powershell
cd backend
.venv\Scripts\Activate.ps1
python -m uvicorn main:app --reload
```

**Frontend (terminal 2, vanuit de root):**

```powershell
cd frontend
npm run dev
```

Beide applicaties kunnen worden gestopt met `Ctrl + C` in de bijbehorende terminal.

## Migratiestatus

Backend-prototype: RSS, chat, TTS en quiz-endpoints. React en TalkingHead-integratie volgen. Eigen links en internetzoeken zijn voorlopig niet beschikbaar via de API. Opslag van antwoorden staat uit totdat privacy is beoordeeld. Sessies staan tijdelijk in geheugen. Niet geschikt voor publieke deployment. De oorspronkelijke synchrone functies draaien via worker threads; `_tts` blijft async. De Gemini-modelnamen zijn ongewijzigd. Het ophalen van nieuws, starten van een gesprek, versturen van chatberichten en genereren van audio zijn getest via Swagger. De overige functionaliteit moet nog verder worden getest.

## Let op

De nieuwslezer is een AI en kan fouten maken. De app laat dit ook zien aan de gebruiker.

## Credits

- [TalkingHead](https://github.com/met4citizen/TalkingHead) door met4citizen (MIT-licentie)
- [three.js](https://threejs.org/)
- Nieuws: [NOS](https://nos.nl)
- Stemmen: Microsoft Edge TTS via [edge-tts](https://github.com/rany2/edge-tts)