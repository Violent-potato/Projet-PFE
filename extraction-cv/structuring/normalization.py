
"""
Normalisation des intitulés de sections de CV.

Le traitement est indépendant de la langue :
il permet de préparer les intitulés français
et anglais pour la classification.
"""

import re
import unicodedata


def normalize_heading(heading: str) -> str:
    """
    Normalise un intitulé de section de CV.

    Étapes :
    1. Vérifier le type de données.
    2. Supprimer les accents.
    3. Convertir en minuscules.
    4. Supprimer la ponctuation.
    5. Normaliser les espaces.
    """

    if not isinstance(heading, str):
        return ""

    # Supprimer les espaces au début et à la fin
    heading = heading.strip()

    # Convertir en minuscules
    heading = heading.lower()

    # Supprimer les accents
    heading = unicodedata.normalize("NFKD", heading)
    heading = "".join(
        char for char in heading
        if not unicodedata.combining(char)
    )

    # Remplacer la ponctuation par des espaces
    heading = re.sub(r"[^\w\s]", " ", heading)

    # Normaliser les espaces multiples
    heading = re.sub(r"\s+", " ", heading)

    return heading.strip()
