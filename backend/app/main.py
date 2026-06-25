from fastapi import FastAPI
from pydantic import BaseModel

from app.services.llm_service import get_available_models, analyze_idea_with_llm

app = FastAPI(
    title="Research Paper Writer AI",
    description="AI system for research idea discussion, gap analysis, and IEEE paper generation.",
    version="0.1.0"
)


class IdeaRequest(BaseModel):
    idea: str
    model: str


@app.get("/")
def home():
    return {
        "message": "Research Paper Writer AI Backend is running"
    }


@app.get("/models")
def models():
    available_models = get_available_models()
    return {
        "models": available_models
    }


@app.post("/analyze-idea")
def analyze_idea(request: IdeaRequest):
    llm_response = analyze_idea_with_llm(
        idea=request.idea,
        model=request.model
    )

    return {
        "user_idea": request.idea,
        "model": request.model,
        "response": llm_response
    }
