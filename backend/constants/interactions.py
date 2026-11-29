KENNIS = ("meerkeuze", "waar_niet_waar")  # hier is een goed of fout antwoord


INTRO = {
    "meerkeuze": ["Quizvraag!", "Even kijken of je goed hebt opgelet.", "Kennisvraag voor jou:"],
    "waar_niet_waar": ["Waar of niet waar?", "Snelle check, waar of niet waar?", "Klopt dit, denk je?"],
    "stelling": ["Stelling!", "Nu ben ik benieuwd wat jij vindt.", "Wat vind jij van deze stelling?"],
    "schaal": ["Even peilen.", "Snelle vraag.", "Geef eens een cijfer van 1 tot 5."],
    "open": ["Nu wil ik echt jouw mening horen.", "Open vraag voor jou.", "Ik ben benieuwd."],
}


GOED = ["Ja, goed zo!", "Helemaal goed!", "Klopt!", "Netjes, dat is goed."]


FOUT = ["Bijna!", "Helaas, net niet.", "Nee, dat klopt niet helemaal."]


WAAROM = ["Waarom vind je dat?", "Oh, interessant. Hoe kom je daarbij?", "Wat is jouw reden?"]


WAAROM_TWIJFEL = ["Wat maakt het lastig om te kiezen?", "Snap ik. Waar twijfel je over?"]


BEDANKT = ["Dank je, goed om te weten.", "Interessant, dank je.", "Oké, helder!", "Dank je voor je eerlijke antwoord."]


OVERSLAAN = ["Prima, dan gaan we door.", "Geen probleem, volgende!", "Is goed."]


RESERVE = [  # als Gemini geen vragen kon maken
    {"soort": "schaal", "tekst": "Hoe belangrijk vind jij dit nieuws?", "laag": "Niet belangrijk", "hoog": "Heel belangrijk"},
    {"soort": "open", "tekst": "Wat vind jij van dit nieuws?"},
]


UITDAGING_SCHEMA = {
    "type": "OBJECT",
    "properties": {
        "meerkeuze": {"type": "ARRAY", "items": {"type": "OBJECT", "properties": {
            "vraag": {"type": "STRING"}, "opties": {"type": "ARRAY", "items": {"type": "STRING"}},
            "juist": {"type": "INTEGER"}, "uitleg": {"type": "STRING"}},
            "required": ["vraag", "opties", "juist", "uitleg"]}},
        "waar_niet_waar": {"type": "ARRAY", "items": {"type": "OBJECT", "properties": {
            "bewering": {"type": "STRING"}, "waar": {"type": "BOOLEAN"}, "uitleg": {"type": "STRING"}},
            "required": ["bewering", "waar", "uitleg"]}},
        "stellingen": {"type": "ARRAY", "items": {"type": "STRING"}},
        "schaal": {"type": "OBJECT", "properties": {
            "vraag": {"type": "STRING"}, "laag": {"type": "STRING"}, "hoog": {"type": "STRING"}},
            "required": ["vraag", "laag", "hoog"]},
        "open": {"type": "ARRAY", "items": {"type": "STRING"}},
    },
    "required": ["meerkeuze", "waar_niet_waar", "stellingen", "schaal", "open"],
}

