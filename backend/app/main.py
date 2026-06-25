from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(
    title="Research Paper Writer AI",
    description="AI system for research idea discussion, gap analysis, and IEEE paper generation.",
    version="0.1.0"
)


class IdeaRequest(BaseModel):
    idea: str


@app.get("/")
def home():
    return {
        "message": "Research Paper Writer AI Backend is running"
    }


@app.post("/analyze-idea")
def analyze_idea(request: IdeaRequest):
    return {
        "user_idea": request.idea,
        "response": "Idea received. In next steps, I will search papers, find gaps, and suggest research directions."
    }
