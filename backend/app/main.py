from fastapi import FastAPI
from pydantic import BaseModel


from app.services.llm_service import get_available_models, analyze_idea_with_llm
from app.services.paper_search_service import search_arxiv_papers

from app.services.llm_service import (
    get_available_models,
    analyze_idea_with_llm,
    analyze_research_gaps
)


app = FastAPI(
    title="Research Paper Writer AI",
    description="AI system for research idea discussion, gap analysis, and IEEE paper generation.",
    version="0.1.0"
)


class IdeaRequest(BaseModel):
    idea: str
    model: str

class PaperSearchRequest(BaseModel):
    query: str
    max_results: int = 10


class GapAnalysisRequest(BaseModel):
    idea: str
    model: str
    papers: list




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


@app.post("/search-papers")
def search_papers(request: PaperSearchRequest):
    papers = search_arxiv_papers(
        query=request.query,
        max_results=request.max_results
    )

    return {
        "query": request.query,
        "total": len(papers),
        "papers": papers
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



@app.post("/analyze-gaps")
def analyze_gaps(request: GapAnalysisRequest):
    gap_analysis = analyze_research_gaps(
        idea=request.idea,
        papers=request.papers,
        model=request.model
    )

    return {
        "idea": request.idea,
        "model": request.model,
        "gap_analysis": gap_analysis
    }
