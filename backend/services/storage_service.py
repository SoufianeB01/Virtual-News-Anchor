import json
from datetime import datetime
from config import OPSLAG
from services.session import S
from services.interaction_service import score_tekst

def sla_op():
    record = {
        "tijd": datetime.now().isoformat(timespec="seconds"),
        "artikel_bron": S.bron,
        "artikel_titel": S.titel,
        "aantal_vragen": S.aantal_vragen,
        "rondes": S.rondes,  # per vraag: soort, vraag, antwoord, goed (bij kennisvragen), toelichting
        "score": score_tekst(),
        "geblokkeerd": S.geblokkeerd,  # alleen aantallen per soort, geen teksten
    }
    with open(OPSLAG, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")

