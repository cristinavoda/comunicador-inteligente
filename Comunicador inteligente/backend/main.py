
from pathlib import Path
import sys

import os

from fastapi import FastAPI

from pydantic import BaseModel, Field

from fastapi.middleware.cors import CORSMiddleware

# Localizamos la carpeta principal del proyecto.
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Añadimos motor-ia a las rutas de importación de Python.
MOTOR_IA_PATH = PROJECT_ROOT / "motor-ia"
sys.path.insert(0, str(MOTOR_IA_PATH))

# Importamos nuestro motor de predicción.
from predictor import NGramPredictor
from corpus_es import TRAINING_SENTENCES
from negative_context_guard import predict_with_negation_guard

class PredictionRequest(BaseModel):
    text: str = Field(
        min_length=1,
        max_length=1000,
        description="Texto que la persona está escribiendo"
    )


# Creamos la aplicación FastAPI.
app = FastAPI(
    title="Hablando - Comunicador Inteligente",
    description="API de predicción de palabras accesible.",
    version="0.1.0"
)

# Direcciones autorizadas para comunicarse con el backend.
allowed_origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",  
    "https://comunicador-inteligente.netlify.app"
]

# Añadimos el dominio del frontend cuando esté publicado.
frontend_url = os.getenv("FRONTEND_URL")

if frontend_url:
    allowed_origins.append(frontend_url.rstrip("/"))

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Entrenamos el predictor al iniciar el backend.
predictor = NGramPredictor(max_context=3)
predictor.train(TRAINING_SENTENCES)


@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "application": "Hablando",
        "version": "0.1.0"
    }


@app.post("/api/predict")
def predict(request: PredictionRequest):

    suggestions = predict_with_negation_guard(
        predictor,
        request.text,
        limit=5
    )

    return {
        "text": request.text,
        "suggestions": suggestions
    }