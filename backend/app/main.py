from fastapi import FastAPI
from pydantic import BaseModel


from app.services.llm_service import get_available_models, analyze_idea_with_llm
from app.services.paper_search_service import search_arxiv_papers

from app.services.llm_service import (
    get_available_models,
    analyze_idea_with_llm,
    analyze_research_gaps
)

from app.services.llm_service import (
    get_available_models,
    analyze_idea_with_llm,
    analyze_research_gaps,
    discuss_research_direction,
    summarize_research_discussion
)

from app.services.llm_service import (
    get_available_models,
    analyze_idea_with_llm,
    analyze_research_gaps,
    discuss_research_direction,
    summarize_research_discussion,
    generate_ieee_research_paper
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

class DiscussionRequest(BaseModel):
    idea: str
    gap_analysis: str
    user_message: str
    chat_history: list
    model: str


class DiscussionSummaryRequest(BaseModel):
    idea: str
    gap_analysis: str
    chat_history: list
    model: str

class PaperGenerationRequest(BaseModel):
    approved_plan: str
    idea: str
    gap_analysis: str
    papers: list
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
    
    
@app.post("/discussion-chat")
def discussion_chat(request: DiscussionRequest):
    response = discuss_research_direction(
        idea=request.idea,
        gap_analysis=request.gap_analysis,
        user_message=request.user_message,
        chat_history=request.chat_history,
        model=request.model
    )

    return {
        "response": response
    }


@app.post("/summarize-discussion")
def summarize_discussion(request: DiscussionSummaryRequest):
    summary = summarize_research_discussion(
        idea=request.idea,
        gap_analysis=request.gap_analysis,
        chat_history=request.chat_history,
        model=request.model
    )

    return {
        "summary": summary
    }
    
@app.post("/generate-paper")
def generate_paper(request: PaperGenerationRequest):
    paper = generate_ieee_research_paper(
        approved_plan=request.approved_plan,
        idea=request.idea,
        gap_analysis=request.gap_analysis,
        papers=request.papers,
        model=request.model
    )

    return {
        "paper": paper
    }
