from pydantic import Field
from schemas.chat import VoiceSettings
from config import MAX_INVOER
class InteractionRequest(VoiceSettings):
    session_id: str
    answer: str = Field(default="", max_length=MAX_INVOER)
