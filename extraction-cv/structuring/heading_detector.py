
"""
Détection des titres de sections dans les CV.

Ce module utilise la taxonomie et la normalisation
pour identifier les titres français et anglais.
"""

import re

from structuring.taxonomy import get_section_type
from structuring.normalization import normalize_heading


def clean_heading_candidate(line: str) -> str:
    """
    Nettoie une ligne avant de vérifier si elle
    correspond à un titre de section.
    """

    if not isinstance(line, str):
        return ""

    line = line.strip()

    # Supprimer les numéros placés au début : 1. Formation
    line = re.sub(r"^\d+\s*[\.\)\-:]\s*", "", line)

    # Supprimer les puces au début
    line = re.sub(r"^[•●▪\-*]\s*", "", line)

    # Supprimer les deux-points à la fin
    line = line.rstrip(":").strip()

    return line


def detect_heading(line: str):
    """
    Détecte si une ligne correspond à un titre de section.

    Retourne les informations du titre détecté
    ou None si aucun titre n'est reconnu.
    """

    if not isinstance(line, str) or not line.strip():
        return None

    cleaned_line = clean_heading_candidate(line)

    section_type = get_section_type(cleaned_line)

    if section_type is None:
        return None

    return {
        "heading": cleaned_line,
        "normalized_heading": normalize_heading(cleaned_line),
        "section": section_type,
    }


def detect_headings(text: str):
    """
    Détecte tous les titres de sections dans un texte de CV.

    Retourne une liste de titres avec leur numéro de ligne.
    """

    if not isinstance(text, str):
        return []

    detected_headings = []

    lines = text.splitlines()

    for line_number, line in enumerate(lines, start=1):

        result = detect_heading(line)

        if result is not None:
            result["line_number"] = line_number
            detected_headings.append(result)

    return detected_headings
