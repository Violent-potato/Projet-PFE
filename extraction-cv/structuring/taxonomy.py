
"""
Taxonomie des sections de CV
----------------------------
Le français est la langue principale.
Les équivalents anglais sont ajoutés pour
permettre la reconnaissance des CV bilingues.
"""

from structuring.normalization import normalize_heading


SECTION_TAXONOMY = {
    "personal_information": {
        "fr": [
            "coordonnées",
            "informations personnelles",
            "informations de contact",
            "contact",
            "état civil",
        ],
        "en": [
            "personal information",
            "personal details",
            "contact information",
        ],
    },

    "profile": {
        "fr": [
            "profil",
            "profil professionnel",
            "résumé professionnel",
            "présentation",
            "à propos",
            "objectif professionnel",
            "à propos de moi",
            "présentation personnelle",
        ],
        "en": [
            "profile",
            "professional profile",
            "professional summary",
            "career objective",
        ],
    },

    "experience": {
        "fr": [
            "expérience professionnelle",
            "expériences professionnelles",
            "expérience",
            "parcours professionnel",
            "expérience de travail",
            "mes expériences",
            "expériences et stages",
            "stages",
        ],
        "en": [
            "work experience",
            "professional experience",
            "employment history",
            "career history",
        ],
    },

    "education": {
        "fr": [
            "formation",
            "formation académique",
            "parcours académique",
            "études",
            "diplômes",
            "cursus universitaire",
            "formation et diplômes",
            "diplômes et formation",
            "parcours scolaire",
        ],
        "en": [
            "education",
            "academic background",
            "educational background",
        ],
    },

    "skills": {
        "fr": [
            "compétences",
            "compétences techniques",
            "compétences professionnelles",
            "compétences transversales",
            "savoir-faire",
            "aptitudes",
            "mes compétences",
            "savoir être",
            "compétences clés",
        ],
        "en": [
            "skills",
            "technical skills",
            "soft skills",
            "core competencies",
        ],
    },

    "projects": {
        "fr": [
            "projets",
            "projets personnels",
            "projets académiques",
            "projets universitaires",
        ],
        "en": [
            "projects",
            "personal projects",
            "academic projects",
        ],
    },

    "certifications": {
        "fr": [
            "certifications",
            "certificats",
            "certifications professionnelles",
            "attestations",
        ],
        "en": [
            "certifications",
            "certificates",
            "professional certifications",
        ],
    },

    "languages": {
        "fr": [
            "langues",
            "langues étrangères",
            "compétences linguistiques",
            "maîtrise des langues",
            "langues maîtrisées",
        ],
        "en": [
            "languages",
            "language skills",
            "foreign languages",
        ],
    },

    "interests": {
        "fr": [
            "centres d'intérêt",
            "centres d'interet",
            "loisirs",
            "activités",
            "activités extra-professionnelles",
        ],
        "en": [
            "interests",
            "hobbies",
            "personal interests",
        ],
    },

    "publications": {
        "fr": [
            "publications",
            "articles scientifiques",
            "publications scientifiques",
        ],
        "en": [
            "publications",
            "research publications",
            "articles",
        ],
    },

    "awards": {
        "fr": [
            "distinctions",
            "récompenses",
            "prix",
            "réalisations",
        ],
        "en": [
            "awards",
            "honors",
            "achievements",
        ],
    },

    "volunteering": {
        "fr": [
            "bénévolat",
            "expérience bénévole",
            "engagement associatif",
        ],
        "en": [
            "volunteering",
            "volunteer experience",
            "community involvement",
        ],
    },

    "references": {
        "fr": [
            "références",
            "références professionnelles",
        ],
        "en": [
            "references",
            "professional references",
        ],
    },
}


def get_section_type(heading: str) -> str | None:
    """
    Identifie la catégorie d'un titre de CV
    en français ou en anglais après normalisation.
    """

    if not isinstance(heading, str):
        return None

    normalized_heading = normalize_heading(heading)

    if not normalized_heading:
        return None

    for section, languages in SECTION_TAXONOMY.items():
        for aliases in languages.values():
            for alias in aliases:
                if normalize_heading(alias) == normalized_heading:
                    return section

    return None
