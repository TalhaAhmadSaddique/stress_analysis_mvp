"""Stress analysis API."""

from __future__ import annotations

import logging
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from services.ai_service import AIServiceError, get_raw_analysis
from services.validation import ValidationError, parse_and_validate

load_dotenv(Path(__file__).resolve().parent / ".env")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Stress Analysis API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class AnalyzeRequest(BaseModel):
    text: str = Field(..., min_length=1)

@app.get("/")
async def root():
    return {"message": "Hello World! Stress Analysis APIs"}

@app.post("/analyze")
async def analyze(body: AnalyzeRequest):
    try:
        raw = await get_raw_analysis(body.text)
        result = parse_and_validate(raw)
        return result
    except (AIServiceError, ValidationError) as e:
        logger.warning(
            "Analyze failed (%s): %s",
            type(e).__name__,
            e,
            exc_info=True,
        )
        return JSONResponse(
            status_code=500,
            content={"error": "AI analysis failed. Please try again."},
        )


@app.get("/health")
async def health():
    return {"status": "ok"}
