import re
from constants.pronunciation import UITSPRAAK


def spreektekst(tekst):
    """Maakt tekst klaar om voor te lezen: afkortingen en tekens uitschrijven."""
    for patroon, vervanging in UITSPRAAK:
        tekst = re.sub(patroon, vervanging, tekst)

    return tekst.strip(" ,")
