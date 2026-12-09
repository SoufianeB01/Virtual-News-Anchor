from pydantic import BaseModel


class VisualRequest(BaseModel):
    session_id: str
    spraak_id: int
