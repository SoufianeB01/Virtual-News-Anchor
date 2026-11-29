from pydantic import BaseModel, Field
from config import MAX_INVOER, MAX_ARTIKEL, STEMMEN, TEMPO
from pydantic import field_validator
class VoiceSettings(BaseModel):
    stem_aan: bool | None = None
    stem: str | None = None
    tempo: str | None = None

    @field_validator("stem", "tempo")
    @classmethod
    def geldige_keuze(cls, waarde, info):
        if waarde is not None and waarde not in (STEMMEN if info.field_name == "stem" else TEMPO):
            raise ValueError("Ongeldige stem of snelheid")
        return waarde

class StartRequest(VoiceSettings):
    link: str | None = None
    tekst: str | None = Field(default=None, max_length=MAX_ARTIKEL)
    titel: str = ""
    stem_aan: bool = True
    zoeken: bool = False
class ChatRequest(VoiceSettings):
    session_id: str
    message: str = Field(max_length=MAX_INVOER)
