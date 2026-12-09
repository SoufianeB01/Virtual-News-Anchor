from contextvars import ContextVar
from types import SimpleNamespace
import uuid


class Session(dict):
    __getattr__ = dict.__getitem__
    __setattr__ = dict.__setitem__


current = ContextVar("session")


class SessionProxy:
    def __getattr__(self, name):
        return getattr(current.get(), name)

    def __setattr__(self, name, value):
        setattr(current.get(), name, value)

    def __delitem__(self, key):
        del current.get()[key]


S = SessionProxy()


def init():
    S.setdefault("fase", "artikel")  # artikel, gesprek, spel, klaar
    S.setdefault("artikel", "")
    S.setdefault("titel", "")
    S.setdefault("bron", "geplakt")
    S.setdefault("berichten", [])
    S.setdefault("nieuw", False)  # speelt de laatste stem automatisch af
    S.setdefault("aantal_vragen", 0)
    S.setdefault("uitdagingen", [])  # de vragen van het spel, in willekeurige volgorde
    S.setdefault("stap", 0)  # bij welke vraag van het spel we zijn
    S.setdefault("keuze", None)  # gekozen eens/oneens bij een stelling
    S.setdefault("reflectie", None)  # oorspronkelijke mening en reflectievraag
    S.setdefault("rondes", [])  # antwoorden van de jongere in het spel
    S.setdefault("stem_aan", True)
    S.setdefault("avatar_aan", True)
    S.setdefault("avatar_sleutel", f"nieuwslezer:{uuid.uuid4().hex[:12]}")  # één avatar per browsertab
    S.setdefault("stem", "Maarten")  # mannenstem, past bij de avatar
    S.setdefault("tempo", "Normaal")
    S.setdefault("geblokkeerd", {})  # aantal afgewezen berichten per categorie
    S.setdefault("zoeken", True)
    S.setdefault("offset", 0)  # welke drie artikelen je ziet


def reset():
    for sleutel in list(S.keys()):
        if sleutel not in ("stem_aan", "avatar_aan", "avatar_sleutel", "stem", "tempo", "zoeken", "offset"):
            del S[sleutel]

    init()
