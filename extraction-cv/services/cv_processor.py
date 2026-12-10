
"""
Service central de traitement des CV.

Orchestre l'extraction et la structuration
des CV PDF et DOCX.
"""

from structuring.structurer import structure_cv
from extractor import extract_cv, ExtractionError


def process_cv(filename: str, content: bytes) -> dict:
    """
    Traite un CV de bout en bout.

    Étapes :
    1. Extraction du texte.
    2. Détection des sections.
    3. Structuration.
    4. Préparation du résultat JSON.
    """

    extraction_result = extract_cv(filename, content)

    structured_sections = structure_cv(
        extraction_result["text"]
    )

    return {
        "status": "success",
        "filename": extraction_result["filename"],
        "format": extraction_result["format"],
        "page_count": extraction_result["page_count"],
        "character_count": extraction_result["character_count"],
        "sections": structured_sections,
        "warnings": extraction_result["warnings"],
    }
