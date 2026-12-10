
import sys

sys.path.insert(0, "extraction-cv")
from structuring.structurer import structure_cv
from structuring.heading_detector import detect_headings
from structuring.semantic_classifier import classify_section_content


def test_detect_french_cv_headings():
    text = """
    PROFIL PROFESSIONNEL
    EXPÉRIENCES PROFESSIONNELLES
    FORMATION ET DIPLÔMES
    COMPÉTENCES TECHNIQUES
    LANGUES MAÎTRISÉES
    """

    results = detect_headings(text)

    sections = [result["section"] for result in results]

    assert sections == [
        "profile",
        "experience",
        "education",
        "skills",
        "languages",
    ]


def test_detect_english_heading():
    result = detect_headings("WORK EXPERIENCE")

    assert len(result) == 1
    assert result[0]["section"] == "experience"


def test_ignore_unknown_heading():
    result = detect_headings("Mon parcours")

    assert result == []




def test_classify_experience_content():
    content = """
    Stage en entreprise.
    Missions : développement et maintenance d'applications.
    Responsabilités au sein de l'équipe technique.
    """

    result = classify_section_content(content)

    assert result is not None
    assert result["section"] == "experience"


def test_classify_education_content():
    content = """
    Master en informatique.
    Diplôme obtenu à l'université.
    Formation académique en intelligence artificielle.
    """

    result = classify_section_content(content)

    assert result is not None
    assert result["section"] == "education"


def test_classify_skills_content():
    content = """
    Python, Java, SQL, JavaScript.
    Programmation et développement avec plusieurs frameworks.
    """

    result = classify_section_content(content)

    assert result is not None
    assert result["section"] == "skills"


def test_ignore_unknown_content():
    result = classify_section_content(
        "Bonjour, merci de consulter mon curriculum vitae."
    )

    assert result is None
def test_structure_cv_normal():
    text = (
        "Formation\n"
        "Master informatique\n"
        "Université Paris-Saclay\n"
        "Expérience professionnelle\n"
        "Stage Python\n"
        "Compétences techniques\n"
        "Python, SQL\n"
    )

    result = structure_cv(text)

    assert result["education"] == (
        "Master informatique\nUniversité Paris-Saclay"
    )
    assert result["experience"] == "Stage Python"
    assert result["skills"] == "Python, SQL"


def test_structure_cv_empty():
    assert structure_cv("") == {}


def test_structure_cv_no_heading():
    assert structure_cv("Python, Java, SQL") == {}


def test_structure_cv_repeated_sections():
    text = (
        "Formation\n"
        "Master informatique\n"
        "Expérience professionnelle\n"
        "Stage Python\n"
        "Formation\n"
        "Licence informatique\n"
    )

    result = structure_cv(text)

    assert result["education"] == (
        "Master informatique\nLicence informatique"
    )
    assert result["experience"] == "Stage Python"
