
"""
API REST pour le traitement des CV.
"""

from fastapi import FastAPI, UploadFile, File, HTTPException

from extractor import extract_cv, ExtractionError
from services.cv_processor import process_cv


app = FastAPI(
    title="CV Extraction API",
    description="API d'extraction et de structuration des CV",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "CV Extraction API is running",
        "docs": "/docs"
    }


@app.post("/api/cv/extract")
async def extract_endpoint(file: UploadFile = File(...)):
    try:
        content = await file.read()

        result = extract_cv(file.filename or "", content)

        return result

    except ExtractionError as error:
        raise HTTPException(status_code=400, detail=str(error))


@app.post("/api/cv/process")
async def process_endpoint(file: UploadFile = File(...)):
    try:
        content = await file.read()

        result = process_cv(
            file.filename or "",
            content
        )

        return result

    except ExtractionError as error:
        raise HTTPException(status_code=400, detail=str(error))
