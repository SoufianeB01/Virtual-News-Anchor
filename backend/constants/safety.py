import re
from google.genai import types

HULP_TEKST = (
    "Wat je schrijft klinkt heftig, en het is goed dat je het zegt. Je hoeft dit niet alleen te dragen. "
    "Praat erover met iemand die je vertrouwt. Je kunt ook gratis en anoniem bellen of chatten met "
    "113 Zelfmoordpreventie: 0800 0113 of 113.nl. Of met de Kindertelefoon: 0800 0432 of kindertelefoon.nl. "
    "Is er direct gevaar? Bel dan 112."
)


CRISIS_PATROON = re.compile(
    r"mezelf (van kant|dood|iets aan|pijn|snijden)|"
    r"\bik (wil|ga) (dood|zelfmoord|er een eind)|"
    r"\bik (pleeg|overweeg|denk (vaak |soms |steeds )?aan) zelfmoord|"
    r"wil niet meer leven|wil er niet meer zijn|"
    r"mijn leven (beëindigen|stoppen)|einde aan mijn leven",
    re.IGNORECASE,
)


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


VEILIGHEID = [
    types.SafetySetting(category=types.HarmCategory.HARM_CATEGORY_HARASSMENT, threshold=types.HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE),
    types.SafetySetting(category=types.HarmCategory.HARM_CATEGORY_HATE_SPEECH, threshold=types.HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE),
    types.SafetySetting(category=types.HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT, threshold=types.HarmBlockThreshold.BLOCK_LOW_AND_ABOVE),
    types.SafetySetting(category=types.HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT, threshold=types.HarmBlockThreshold.BLOCK_ONLY_HIGH),
]


CATEGORIEEN = ["ok", "onzin", "off_topic", "gevaarlijk", "beledigend", "manipulatie", "persoonlijk", "crisis"]

