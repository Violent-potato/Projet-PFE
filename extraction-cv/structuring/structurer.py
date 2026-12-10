
"""
Structuration du texte extrait d'un CV.

Associe les titres détectés à leur contenu
et organise le CV par catégories.
"""

from structuring.heading_detector import detect_headings


def structure_cv(text: str) -> dict:
    """
    Transforme le texte brut d'un CV en sections structurées.
    """

    if not isinstance(text, str) or not text.strip():
        return {}

    headings = detect_headings(text)

    if not headings:
        return {}

    lines = text.splitlines()
    sections = {}

    for index, heading in enumerate(headings):

        section_name = heading["section"]
        start_line = heading["line_number"]

        # Ligne suivant le titre
        start_index = start_line

        # Position du prochain titre
        if index + 1 < len(headings):
            end_index = headings[index + 1]["line_number"] - 1
        else:
            end_index = len(lines)

        content_lines = lines[start_index:end_index]

        content = "\n".join(
            line.strip()
            for line in content_lines
            if line.strip()
        )

        if content:
            if section_name in sections:
                sections[section_name] += "\n" + content
            else:
                sections[section_name] = content

    return sections
