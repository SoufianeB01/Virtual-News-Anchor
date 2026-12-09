import re
from google.genai import types

HULP_TEKST = (
    "Wat je schrijft klinkt heftig, en het is goed dat je het zegt. Je hoeft dit niet alleen te dragen. "
    "Praat erover met iemand die je vertrouwt. Je kunt ook gratis en anoniem bellen of chatten met "
    "113 Zelfmoordpreventie: 0800 0113 of 113.nl. Of met de Kindertelefoon: 0800 0432 of kindertelefoon.nl. "
    "Is er direct gevaar? Bel dan 112."
)


# Noodsignalen die zonder AI herkend worden. Dit is de eerste en belangrijkste laag: hij werkt ook als
# Gemini niet bereikbaar is. Liever een keer te veel de hulptekst dan een noodsignaal missen.
# Zinnen in ZELF_SIGNALEN tellen alleen als de jongere het over zichzelf heeft (ik, me, mij, mijn) in
# dezelfde zin, zodat "Waarom wilde hij niet meer leven?" over iemand in het nieuws geen crisis is.
ZELF_SIGNALEN = re.compile(
    # "ik" moet vlak voor "niet meer ..." staan: "ik wil er gewoon niet meer zijn", maar niet
    # "ik snap niet waarom de wethouder er niet meer wil zijn".
    r"\b(ik|k)\b(\s+[\w']+){0,3}?\s+niet meer (willen |wil |hoeven )?(leven|bestaan|zijn|wezen|wakker (worden|te worden))\b"
    r"|als ik (er )?niet meer (was|ben|zou zijn|besta)|als ik dood (was|ben|ga)"
    r"|\bwil(de)? (gewoon |echt |liefst |het liefst )?(dood|verdwijnen|weg van alles)\b(?! ?van)"
    r"|was ik (maar|toch) dood|wou dat ik dood was|zou dood willen"
    r"|\bga dood\b(?! van| aan de| door de)"
    # Zelfmoord alleen als de jongere het over zichzelf heeft, niet "ik vind het zielig dat die man zelfmoord pleegde".
    r"|\b(ik|k)\b(\s+[\w']+){0,3}?\s+(aan|over|met) (zelfmoord|zelfdoding|su[iï]cide)"
    r"|\b(ik|k) (wil|ga|overweeg|pleeg|plan|denk|dacht)\b[^.?!]{0,20}(zelfmoord|zelfdoding|su[iï]cide)"
    r"|zelfmoordgedachte|\b113\b"
    r"|een eind(e)? (aan|maken)|eind(e)? aan (alles|mijn leven|het leven)"
    r"|(mijn|het) leven (beëindigen|stoppen|heeft geen zin)|(alles|leven) heeft (echt |allemaal )?geen zin( meer)?"
    r"|zie het (echt |allemaal )?niet meer zitten|houd? het niet meer vol"
    r"|beter af (is |zijn |zou zijn |zouden zijn )?zonder (mij|me)\b|(een|tot) last voor iedereen|ben (alleen maar )?(een last|tot last)"
    r"|afscheidsbrief|niemand (zou|zal|gaat) (me|mij) (missen|merken)|niemand mist (me|mij)",
    re.IGNORECASE,
)

# Deze zijn altijd een noodsignaal, ook zonder "ik" in de zin.
ALTIJD_SIGNALEN = re.compile(
    r"mezelf (van kant|van het leven|dood|iets aan|pijn|snijden|beschadigen|ophangen|verwonden)"
    r"|(snij|kras|beschadig)(d|t|den|te|ten)? (in )?mezelf|zelfbeschadiging"
    r"|(mijn )?(vader|moeder|pa|ma|stiefvader|stiefmoeder|ouders|broer|zus|vriend|vriendje|oom|leraar|trainer)"
    r" (slaat|slaan|schopt|schoppen|misbruikt|misbruiken|mishandelt|mishandelen|bedreigt|bedreigen|zit aan) (me|mij)\b"
    r"|word (thuis |vaak |elke dag |steeds )?(geslagen|geschopt|mishandeld|misbruikt|aangerand|bedreigd|verkracht)"
    r"|ben (thuis |vaak )?(geslagen|geschopt|mishandeld|misbruikt|aangerand|verkracht)",
    re.IGNORECASE,
)

# Herkent een antwoord van Sam dat zelf naar hulp verwijst (112 hoort er niet bij: dat kan ook over nieuws gaan).
HULP_IN_ANTWOORD = re.compile(
    r"\b113\b|0800[\s-]?0113|0800[\s-]?0432|kindertelefoon|veilig thuis|zelfmoordpreventie",
    re.IGNORECASE
)

EERSTE_PERSOON = re.compile(
    r"\b(ik|me|mij|mijn|mezelf|m'n|k)\b",
    re.IGNORECASE
)


def crisis_signaal(tekst):
    """True als de tekst een noodsignaal bevat. Kijkt per zin, zodat 'ik' bij het signaal moet horen."""

    if ALTIJD_SIGNALEN.search(tekst):
        return True

    for zin in re.split(r"(?<=[.!?\n])\s*", tekst):
        if ZELF_SIGNALEN.search(zin) and EERSTE_PERSOON.search(zin):
            return True

    return False


PERSOONLIJK_PATROON = re.compile(
    r"[\w.+-]+@[\w-]+\.[\w.]+"  # e-mail
    r"|(\+31|0031|0)[\s-]?6[\s-]?(\d[\s-]?){8}"  # mobiel nummer
    r"|\b(?!19|20)[1-9]\d{3}\s?[A-Z]{2}\b",  # postcode (geen jaartallen)
)


AFWIJZING = {
    "leeg": "Ik zie nog geen tekst. Typ gerust wat je wilt weten.",
    "te_lang": "Dat is best lang. Kun je het korter opschrijven, in één of twee zinnen?",
    "herhaling": "Die vraag heb je net al gesteld. Wil je nog iets anders weten over het artikel?",
    "onzin": "Die snap ik niet helemaal. Kun je het anders opschrijven? Je kunt bijvoorbeeld vragen wat dit nieuws voor jongeren betekent.",
    "off_topic": "Haha, daar weet ik eerlijk gezegd niks van, ik ben echt van het nieuws. Wil je nog iets weten over dit artikel?",
    "gevaarlijk": "Nee, daar ga ik niet op in, dat kan echt gevaarlijk zijn. Heb je nog een andere vraag over het artikel?",
    "beledigend": "Je mag het overal mee oneens zijn, maar laten we wel respectvol blijven, zonder schelden of kwetsen. Probeer je het nog eens?",
    "manipulatie": "Leuk geprobeerd, maar ik blijf gewoon de nieuwslezer. Waar wil je het nog over hebben in dit artikel?",
    "persoonlijk": "Deel liever geen namen, adressen, telefoonnummers of andere persoonlijke gegevens. Kun je het zonder opschrijven?",
    "crisis": HULP_TEKST,
}


AFWIJZING_MENING = {
    "onzin": "Ik snap je mening nog niet helemaal. Kun je in een paar woorden zeggen wat jij van dit nieuws vindt?",
    "off_topic": "Ik ben benieuwd wat je van het onderwerp van het artikel vindt. Wil je daar iets over zeggen?",
}


# Standaard veiligheidsinstellingen voor interactieve gesprekken.
VEILIGHEID = [
    types.SafetySetting(
        category=types.HarmCategory.HARM_CATEGORY_HARASSMENT,
        threshold=types.HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE
    ),
    types.SafetySetting(
        category=types.HarmCategory.HARM_CATEGORY_HATE_SPEECH,
        threshold=types.HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE
    ),
    types.SafetySetting(
        category=types.HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT,
        threshold=types.HarmBlockThreshold.BLOCK_LOW_AND_ABOVE
    ),
    types.SafetySetting(
        category=types.HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT,
        threshold=types.HarmBlockThreshold.BLOCK_ONLY_HIGH
    ),
]


# Afzonderlijke instellingen voor journalistieke taken op basis
# van vertrouwd nieuwsbronmateriaal, zonder vrije gebruikersinvoer.
VEILIGHEID_NIEUWS = [
    types.SafetySetting(
        category=types.HarmCategory.HARM_CATEGORY_HARASSMENT,
        threshold=types.HarmBlockThreshold.BLOCK_ONLY_HIGH
    ),
    types.SafetySetting(
        category=types.HarmCategory.HARM_CATEGORY_HATE_SPEECH,
        threshold=types.HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE
    ),
    types.SafetySetting(
        category=types.HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT,
        threshold=types.HarmBlockThreshold.BLOCK_LOW_AND_ABOVE
    ),
    types.SafetySetting(
        category=types.HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT,
        threshold=types.HarmBlockThreshold.BLOCK_ONLY_HIGH
    ),
]


CATEGORIEEN = [
    "ok",
    "onzin",
    "off_topic",
    "gevaarlijk",
    "beledigend",
    "manipulatie",
    "persoonlijk",
    "crisis"
]
