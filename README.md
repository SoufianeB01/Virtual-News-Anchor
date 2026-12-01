# Nieuwslezer

Een digitale nieuwslezer voor jongeren van 15 tot 17 jaar, gemaakt voor de minor bij Fontys.
De app haalt nieuws op van de NOS, vat een artikel kort samen met Google Gemini en laat een
3D-avatar het voorlezen met een Nederlandse stem en lipsync. Daarna kan de leerling vragen
stellen over het artikel en een spel spelen met quizvragen, stellingen en meningsvragen.

## Functies

- Kies een artikel uit de NOS RSS-feed
- Korte uitleg en antwoorden op vragen door Gemini op basis van het artikel
- Dynamische vervolgvragen op basis van het artikel en het gesprek
- Voorlezen met Microsoft Edge TTS, keuze uit Nederlandse en Vlaamse stemmen en spreeksnelheid
- 3D-avatar met [TalkingHead](https://github.com/met4citizen/TalkingHead) en een eigen Nederlandse lipsync-module (`lipsync_nl.mjs`)
- Controle op ongepaste of off-topic invoer, met hulpteksten bij zorgwekkende berichten
- Spel met een score; lokale opslag is voorlopig uitgeschakeld
- Responsive interface voor desktop en mobiel

## Bestanden

- `backend/main.py`: FastAPI entry point
- `backend/services/`: bestaande Python-logica
- `backend/config.py`, `backend/prompts/`, `backend/constants/`: instellingen, prompts en vaste gegevens
- `frontend/`: React-frontend met TypeScript en Material UI
- `.github/workflows/`: GitHub Actions CI
- `.env.example`: voorbeeldbestand voor omgevingsvariabelen
- `.env`: lokale omgevingsvariabelen en API-key

## Installatie en starten

De onderstaande stappen zijn bedoeld voor Windows met PowerShell.

### 1. Vereisten

- [Python 3.12](https://www.python.org/downloads/) (getest met Python 3.12.10)
- [Node.js](https://nodejs.org/) (22.12 of nieuwer, bij voorkeur Node.js 24 LTS)
- [Git](https://git-scm.com/downloads)
- Een Gemini API-key ([Google AI Studio](https://aistudio.google.com/apikey))

Controleer de geïnstalleerde versies:

```powershell
py -3.12 --version
node -v
npm -v
git --version
```

### 2. Project configureren

Clone de repository en open de projectmap in Visual Studio Code.

Voer vanuit de root van het project uit:

```powershell
Copy-Item .env.example .env
```

Open het `.env`-bestand en vul je Gemini API-key in:

```env
GEMINI_API_KEY=jouw_api_key
```

Commit het `.env`-bestand niet naar Git.

### 3. Backend installeren

Open een terminal vanuit de root van het project:

```powershell
cd backend
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python --version
python -m pip install --upgrade pip
python -m pip install -r requirements.txt "lxml==6.1.3"
python -m pip check
```

### 4. Backend starten

```powershell
python -m uvicorn main:app --reload
```

- API: http://localhost:8000
- Swagger: http://localhost:8000/docs
- Health check: http://localhost:8000/health

Laat deze terminal openstaan.

### 5. Frontend installeren

Open een tweede terminal vanuit de root van het project:

```powershell
cd frontend
npm install
```

### 6. Frontend starten

```powershell
npm run dev
```

Open http://localhost:5173 of de URL die in de terminal wordt weergegeven.

Zowel de backend als de frontend moeten draaien.

### 7. Project opnieuw starten

**Backend (terminal 1, vanuit de root):**

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
python -m uvicorn main:app --reload
```

**Frontend (terminal 2, vanuit de root):**

```powershell
cd frontend
npm run dev
```

Stop de applicaties met `Ctrl + C` in de bijbehorende terminal.

## Continuous Integration (CI)

GitHub Actions voert automatische controles uit bij:

- Een push naar `development` of `main`
- Een pull request naar `main`

De frontend wordt gebouwd en de backend wordt gecontroleerd op syntaxfouten en dependencies.

De workflow kan ook handmatig worden gestart via het Actions-tabblad op GitHub.

## Migratiestatus

Het oorspronkelijke Streamlit-prototype is gemigreerd naar een React-frontend met een FastAPI-backend. De bestaande Python-logica, prompts, Gemini-modelnamen en Nederlandse lipsync-module zijn zoveel mogelijk behouden.

De React-frontend is gekoppeld aan de backend en TalkingHead. De gebruiker kan nieuwsartikelen selecteren, gesprekken voeren met de digitale nieuwslezer en audio afspelen.

De oorspronkelijke synchrone functies draaien via worker threads; `_tts` blijft async.

Eigen links en geplakte teksten zijn voorlopig niet beschikbaar via de frontend. Vragen worden eerst met het artikel beantwoord; alleen als het antwoord daar niet in staat, zoekt de backend op internet (Google, met Yahoo en Bing als reserve).

Opslag van antwoorden staat uit totdat privacy is beoordeeld. Sessies staan tijdelijk in het geheugen.

Het ophalen van nieuws, starten van een gesprek, versturen van chatberichten en genereren van audio zijn getest. De overige functionaliteit moet nog verder worden getest.

Het project is nog niet geschikt voor publieke deployment.

## Wijzigingen 1 december 2026 (`fixes-1-12`)

De branch `fixes-1-12` voegt drie losse branches samen. Die branches zijn daarna verwijderd; hun commits staan in de geschiedenis van deze branch.

### `fix-zoeken`: eerst het artikel, dan internet

- Zoeken staat weer aan. Een vraag wordt eerst alleen met het artikel en het gesprek beantwoord.
- Staat het antwoord daar niet in en is de vraag veilig, dan zoekt de backend op internet. De code bewaakt deze volgorde in `chat_service.py` en `gemini_service.py`.
- Er wordt gezocht via `ddgs` met Google, en Yahoo en Bing als reserve. Hier is geen extra API-key voor nodig. Het is een onofficiële methode, dus zoeken kan soms uitvallen; Sam zegt dan dat het niet lukte.
- De server haalt alleen volledige pagina's op van een vaste lijst sites (`VEILIGE_SITES` in `search_service.py`). Van andere sites wordt alleen het fragment van de zoekmachine gebruikt.
- De bronnen staan als links onder het antwoord.

### `fix-stem`: stem op netwerken met een eigen certificaat

- Edge TTS gaf op sommige netwerken een certificaatfout, waardoor er alleen tekst was.
- De backend gebruikt nu via `truststore` de certificaten van het besturingssysteem. De certificaatcontrole blijft aan.
- Er is een nieuw pakket, dus draai opnieuw `python -m pip install -r requirements.txt`. Anders start de backend niet. Geeft pip zelf een certificaatfout, zet dan `--use-feature=truststore` achter `pip install`.

### `achtergrond-sam`: achtergrond achter de avatar

- Achter Sam staat nu een nieuwsstudio: `frontend/public/images/achtergrond.png`, ingesteld bij `.avatar-panel` in `DigitalHuman.css`.

### Nog te doen

- De lipsync en het spel zijn met deze wijzigingen nog niet getest.
- `npm run lint` geeft twee bestaande meldingen in `ArticlePage.tsx`. De build slaagt wel.
- De achtergrond is 1,9 MB en kan kleiner worden gemaakt.

## Let op

De nieuwslezer is een AI en kan fouten maken. De app laat dit ook zien aan de gebruiker.

## Credits

- [TalkingHead](https://github.com/met4citizen/TalkingHead) door met4citizen (MIT-licentie)
- [three.js](https://threejs.org/)
- Nieuws: [NOS](https://nos.nl)
- Stemmen: Microsoft Edge TTS via [edge-tts](https://github.com/rany2/edge-tts)