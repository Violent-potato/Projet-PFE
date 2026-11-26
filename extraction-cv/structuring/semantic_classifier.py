
"""
Classification du contenu des sections d'un CV.

Cette première version utilise des mots-clés et des expressions
caractéristiques pour estimer la catégorie d'un bloc de texte.
"""

import re
from collections import defaultdict

from structuring.normalization import normalize_heading


SECTION_KEYWORDS = {
    "profile": [
        "objectif professionnel",
        "profil professionnel",
        "a propos de moi",
        "passionne",
        "professionnel motive",
        "a la recherche",
    ],
    "experience": [
        "experience professionnelle",
        "entreprise",
        "poste occupe",
        "missions",
        "responsabilites",
        "stage",
        "stagiaire",
        "client",
        "equipe",
        "projet realise",
        "janvier",
        "fevrier",
        "mars",
        "avril",
        "mai",
        "juin",
        "juillet",
        "aout",
        "septembre",
        "octobre",
        "novembre",
        "decembre",
        "work experience",
        "responsibilities",
        "internship",
    ],
    "education": [
        "universite",
        "ecole",
        "diplome",
        "licence",
        "master",
        "ingenieur",
        "baccalaureat",
        "formation academique",
        "academic degree",
        "university",
    ],
    "skills": [
        "competences techniques",
        "langage de programmation",
        "programmation",
        "python",
        "java",
        "javascript",
        "sql",
        "html",
        "css",
        "framework",
        "frameworks",
        "outils informatiques",
        "soft skills",
        "technical skills",
    ],
    "projects": [
        "projet",
        "projets realises",
        "developpement d une application",
        "conception d une application",
        "realisation d une application",
        "application web",
        "application mobile",
        "github",
        "project",
        "developed",
    ],
    "certifications": [
        "certification",
        "certifie",
        "certificat",
        "attestation",
        "certificate",
        "certified",
    ],
    "languages": [
        "langues parlees",
        "langue maternelle",
        "francais",
        "anglais",
        "espagnol",
        "allemand",
        "niveau linguistique",
        "bilingue",
        "fluent",
    ],
    "interests": [
        "centres d interet",
        "loisirs",
        "benevolat personnel",
        "sport",
        "lecture",
        "voyage",
        "hobbies",
        "interests",
    ],
    "publications": [
        "publication",
        "publications",
        "article scientifique",
        "recherche publiee",
        "journal",
        "conference",
    ],
    "awards": [
        "prix",
        "recompense",
        "distinction",
        "laureat",
        "award",
        "winner",
    ],
    "volunteering": [
        "benevolat",
        "volontariat",
        "association",
        "engagement associatif",
        "volunteer",
        "volunteering",
    ],
    "references": [
        "references",
        "personnes de reference",
        "reference professionnelle",
        "referees",
    ],
}


def classify_section_content(content: str, min_score: int = 2):
    """
    Classe un bloc de texte selon son contenu.

    Retourne un dictionnaire contenant la catégorie et les scores,
    ou None si le contenu ne fournit pas assez d'indices.
    """

    if not isinstance(content, str) or not content.strip():
        return None

    normalized_content = normalize_heading(content)

    scores = defaultdict(int)

    for section, keywords in SECTION_KEYWORDS.items():
        for keyword in keywords:
            normalized_keyword = normalize_heading(keyword)

            # Recherche de l'expression complète, pas d'une sous-chaîne.
            pattern = r"(?<!\w)" + re.escape(normalized_keyword) + r"(?!\w)"

            if re.search(pattern, normalized_content):
                scores[section] += 1

    if not scores:
        return None

    best_section = max(scores, key=scores.get)
    best_score = scores[best_section]

    if best_score < min_score:
        return None

    return {
        "section": best_section,
        "score": best_score,
        "scores": dict(scores),
    }
