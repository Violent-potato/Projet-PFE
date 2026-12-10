from contextlib import asynccontextmanager
from threading import RLock
from typing import Literal

from fastapi import FastAPI, HTTPException, Request, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from extractor import extract_cv, ExtractionError
from structuring.structurer import structure_cv
from services.cv_processor import process_cv

from correction.grammar_corrector import GrammarCorrector
from correction.apply_corrections import apply_accepted_corrections
from correction.professional_rewriter import rewrite_text
from correction.mock_rewriter import MockRewriterProvider


# --------------------------------------------------
# Modeles des donnees
# --------------------------------------------------

class TextRequest(BaseModel):
    text: str = Field(min_length=1, max_length=100_000)
    language: Literal["fr", "en"] = "fr"


class CorrectionItem(BaseModel):
    id: str
    original: str
    suggestions: list[str]
    offset: int
    length: int


class ApplyCorrectionsRequest(BaseModel):
    original_text: str
    corrections: list[CorrectionItem]
    accepted_suggestions: dict[str, str]


# --------------------------------------------------
# Gestion du cycle de vie
# --------------------------------------------------

@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.grammar_correctors = {}
    app.state.grammar_lock = RLock()

    yield

    with app.state.grammar_lock:
        for corrector in app.state.grammar_correctors.values():
            corrector.close()

        app.state.grammar_correctors.clear()


app = FastAPI(
    title="CV Analysis API",
    description=(
        "API unifiee d'extraction, de structuration, "
        "de correction grammaticale et de reformulation des CV."
    ),
    version="2.0.0",
    lifespan=lifespan,
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --------------------------------------------------
# Fonction utilitaire : correction grammaticale
# --------------------------------------------------

def get_grammar_corrections(request: Request, text: str, language: str):
    with request.app.state.grammar_lock:
        correctors = request.app.state.grammar_correctors

        if language not in correctors:
            correctors[language] = GrammarCorrector(language)

        corrector = correctors[language]
        return corrector.check_text(text)


# --------------------------------------------------
# Endpoints generaux
# --------------------------------------------------

@app.get("/")
def home():
    return {
        "message": "CV Analysis API is running",
        "docs": "/docs",
    }


@app.get("/health")
def health():
    return {
        "status": "ok",
        "message": "L'API fonctionne correctement.",
    }


# --------------------------------------------------
# Extraction du CV
# --------------------------------------------------

@app.post("/api/cv/extract")
async def extract_endpoint(file: UploadFile = File(...)):
    try:
        content = await file.read()

        return extract_cv(
            file.filename or "cv",
            content,
        )

    except ExtractionError as error:
        raise HTTPException(
            status_code=400,
            detail={
                "code": error.code,
                "message": error.message,
            },
        )


# --------------------------------------------------
# Extraction et structuration du CV
# --------------------------------------------------

@app.post("/api/cv/process")
async def process_endpoint(file: UploadFile = File(...)):
    try:
        content = await file.read()

        return process_cv(
            file.filename or "cv",
            content,
        )

    except ExtractionError as error:
        raise HTTPException(
            status_code=400,
            detail={
                "code": error.code,
                "message": error.message,
            },
        )


# --------------------------------------------------
# Correction grammaticale d'un texte
# --------------------------------------------------

@app.post("/correction/grammar")
def grammar_correction(data: TextRequest, request: Request):
    try:
        corrections = get_grammar_corrections(
            request,
            data.text,
            data.language,
        )

        return {
            "original_text": data.text,
            "language": data.language,
            "correction_count": len(corrections),
            "corrections": corrections,
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=(
                "Erreur lors de la correction grammaticale : "
                f"{error}"
            ),
        )


# --------------------------------------------------
# Application des corrections acceptees
# --------------------------------------------------

@app.post("/correction/apply")
def apply_corrections(data: ApplyCorrectionsRequest):

    corrections = [
        correction.model_dump()
        for correction in data.corrections
    ]

    try:
        corrected_text = apply_accepted_corrections(
            data.original_text,
            corrections,
            data.accepted_suggestions,
        )

        return {
            "original_text": data.original_text,
            "corrected_text": corrected_text,
        }

    except (ValueError, KeyError, TypeError) as error:
        raise HTTPException(
            status_code=422,
            detail=str(error),
        )


# --------------------------------------------------
# Reformulation professionnelle
# --------------------------------------------------

@app.post("/correction/rewrite")
def professional_rewriting(data: TextRequest):

    try:
        provider = MockRewriterProvider()

        suggestions = rewrite_text(
            data.text,
            data.language,
            provider,
        )

        return {
            "original_text": data.text,
            "language": data.language,
            "provider": "mock",
            "is_simulated": True,
            "suggestions": suggestions,
        }

    except (ValueError, TypeError) as error:
        raise HTTPException(
            status_code=422,
            detail=str(error),
        )


# --------------------------------------------------
# Analyse existante : extraction + correction
# --------------------------------------------------

@app.post("/cv/analyze")
async def analyze_cv(
    request: Request,
    file: UploadFile = File(...),
    language: Literal["fr", "en"] = Form("fr"),
):
    try:
        content = await file.read()

        extraction = extract_cv(
            file.filename or "cv",
            content,
        )

        text = extraction["text"]

        if not text.strip():
            return {
                **extraction,
                "language": language,
                "correction_count": 0,
                "corrections": [],
            }

        corrections = get_grammar_corrections(
            request,
            text,
            language,
        )

        return {
            **extraction,
            "language": language,
            "correction_count": len(corrections),
            "corrections": corrections,
        }

    except ExtractionError as error:
        raise HTTPException(
            status_code=400,
            detail={
                "code": error.code,
                "message": error.message,
            },
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Erreur lors de l'analyse du CV : {error}",
        )


# --------------------------------------------------
# NOUVELLE ANALYSE UNIFIEE
# Extraction + structuration + correction + reformulation
# --------------------------------------------------

@app.post("/api/cv/full-analysis")
async def full_cv_analysis(
    request: Request,
    file: UploadFile = File(...),
    language: Literal["fr", "en"] = Form("fr"),
):
    try:
        # 1. Lecture du fichier
        content = await file.read()

        # 2. Extraction : effectuee une seule fois
        extraction = extract_cv(
            file.filename or "cv",
            content,
        )

        text = extraction["text"]

        # 3. Structuration
        sections = structure_cv(text)

        # Initialisation des resultats
        corrections = []
        rewriting_suggestions = []
        analysis_errors = []

        # 4. Correction grammaticale
        if text.strip():
            try:
                corrections = get_grammar_corrections(
                    request,
                    text,
                    language,
                )
            except Exception as error:
                analysis_errors.append({
                    "component": "grammar",
                    "message": str(error),
                })

        # 5. Reformulation professionnelle (simulation)
        if text.strip():
            try:
                provider = MockRewriterProvider()

                rewriting_suggestions = rewrite_text(
                    text,
                    language,
                    provider,
                )

            except (ValueError, TypeError, Exception) as error:
                analysis_errors.append({
                    "component": "rewriting",
                    "message": str(error),
                })

        # 6. Reponse globale
        return {
            "status": "success",
            "filename": extraction["filename"],
            "format": extraction["format"],
            "page_count": extraction["page_count"],
            "character_count": extraction["character_count"],
            "language": language,

            "sections": sections,

            "grammar": {
                "correction_count": len(corrections),
                "corrections": corrections,
            },

            "rewriting": {
                "provider": "mock",
                "is_simulated": True,
                "suggestions": rewriting_suggestions,
            },

            "warnings": extraction.get("warnings", []),
            "analysis_errors": analysis_errors,
        }

    except ExtractionError as error:
        raise HTTPException(
            status_code=400,
            detail={
                "code": error.code,
                "message": error.message,
            },
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Erreur lors de l'analyse complete : {error}",
        )
