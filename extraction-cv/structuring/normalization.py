
import re
import unicodedata



def repair_spacing_accents(text: str) -> str:
    """Répare les accents séparés lors de l'extraction PDF."""

    accents = {
        "\u00b4": {  # Accent aigu
            "a": "á", "e": "é", "i": "í", "o": "ó", "u": "ú",
            "A": "Á", "E": "É", "I": "Í", "O": "Ó", "U": "Ú",
        },
        "`": {  # Accent grave
            "a": "à", "e": "è", "i": "ì", "o": "ò", "u": "ù",
            "A": "À", "E": "È", "I": "Ì", "O": "Ò", "U": "Ù",
        },
        "^": {  # Accent circonflexe
            "a": "â", "e": "ê", "i": "î", "o": "ô", "u": "û",
            "A": "Â", "E": "Ê", "I": "Î", "O": "Ô", "U": "Û",
        },
        "\u02c6": {  # Variante Unicode du circonflexe
            "a": "â", "e": "ê", "i": "î", "o": "ô", "u": "û",
            "A": "Â", "E": "Ê", "I": "Î", "O": "Ô", "U": "Û",
        },
        "\u00a8": {  # Tréma
            "a": "ä", "e": "ë", "i": "ï", "o": "ö", "u": "ü",
            "A": "Ä", "E": "Ë", "I": "Ï", "O": "Ö", "U": "Ü",
        },
    }

    pattern = r"([\u00b4`^\u02c6\u00a8])\s*([AEIOUaeiou])"

    def replace(match):
        accent, vowel = match.groups()
        return accents[accent][vowel]

    text = re.sub(pattern, replace, text)

    # Réparation de la cédille séparée
    text = re.sub(r"\u00b8\s*[cC]", lambda m: "ç" if "c" in m.group() else "Ç", text)

    return text



def normalize_heading(heading: str) -> str:
    """
    Normalise un intitulé de section de CV :
    réparation des accents, minuscules, suppression des accents,
    ponctuation et espaces multiples.
    """

    if not isinstance(heading, str):
        return ""

    heading = repair_spacing_accents(heading.strip())
    heading = heading.lower()

    heading = unicodedata.normalize("NFKD", heading)
    heading = "".join(
        char for char in heading
        if not unicodedata.combining(char)
    )

    heading = re.sub(r"[^\w\s]", " ", heading)
    heading = re.sub(r"\s+", " ", heading)

    return heading.strip()
