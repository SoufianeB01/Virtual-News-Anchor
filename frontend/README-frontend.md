# Frontend Sam

Vervang de bestaande src en public mappen volledig, zodat oude bestanden niet blijven staan. Kopieer index.html en vite.config.ts. Behoud package.json en package-lock.json met de werkende Rolldown-override.

Installeer indien nodig:

```powershell
npm install @mui/material @emotion/react @emotion/styled @mui/icons-material react-router-dom
npm run dev
```

Start ook de FastAPI-backend op localhost:8000. De API-functies staan in src/services/api.ts. De layout staat in MainLayout; theme.css bevat alleen globale basisstijl en kleuren. TalkingHead gebruikt de bestaande CDN-imports en het GLB-model. De algemene welkomstchat is lokaal; microfoon, internetzoeken en stemkeuze zijn nog niet aangesloten.

De TypeScript-syntaxis is gecontroleerd; een volledige browser- en buildtest is nog nodig.
