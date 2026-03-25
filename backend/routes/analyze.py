"""
POST /api/analyze — orchestrates all AI/ML services and returns combined analysis.
"""

import time
from collections import defaultdict
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from services.complexity_predictor import predict_complexity
from services.code_embeddings import find_similar_problems
from services.bedrock_service import analyze_with_nova
from services.prompt_builder import detect_language

router = APIRouter()

# Simple in-memory rate limiter
_rate_limits: dict[str, list[float]] = defaultdict(list)
RATE_LIMIT = 20  # requests per hour
RATE_WINDOW = 3600  # 1 hour in seconds


class AnalyzeRequest(BaseModel):
    code: str = Field(..., min_length=1, max_length=5000)
    language: str = Field(default="python")


class AnalyzeResponse(BaseModel):
    detectedLanguage: dict
    mlComplexity: dict
    similarProblems: list
    explanation: dict
    complexity: dict
    quiz: list


def _check_rate_limit(client_ip: str) -> bool:
    """Check if client has exceeded rate limit."""
    now = time.time()
    # Clean old entries
    _rate_limits[client_ip] = [
        t for t in _rate_limits[client_ip] if now - t < RATE_WINDOW
    ]
    if len(_rate_limits[client_ip]) >= RATE_LIMIT:
        return False
    _rate_limits[client_ip].append(now)
    return True


@router.post("/analyze", response_model=AnalyzeResponse)
async def analyze_code(request: AnalyzeRequest):
    """Analyze code using all 4 AI/ML layers."""

    code = request.code.strip()
    language = request.language

    if not code:
        raise HTTPException(status_code=400, detail="Code cannot be empty")

    if len(code) > 5000:
        raise HTTPException(status_code=400, detail="Code must be under 5000 characters")

    # ML Model 1: Language detection (server-side fallback)
    detected = detect_language(code)

    # ML Model 2: Complexity prediction (scikit-learn)
    ml_complexity = predict_complexity(code, language)

    # ML Model 3: Code similarity (CodeBERT embeddings)
    similar_problems = find_similar_problems(code)

    # LLM: Amazon Nova Lite (explanations + quiz)
    nova_result = analyze_with_nova(code, language)

    return AnalyzeResponse(
        detectedLanguage=detected,
        mlComplexity=ml_complexity,
        similarProblems=similar_problems,
        explanation=nova_result.get("explanation", {}),
        complexity=nova_result.get("complexity", {}),
        quiz=nova_result.get("quiz", []),
    )
