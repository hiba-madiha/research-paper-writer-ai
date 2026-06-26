import os
import requests

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")


def get_available_models():
    try:
        response = requests.get(f"{OLLAMA_URL}/api/tags")
        response.raise_for_status()
        data = response.json()
        return [model["name"] for model in data.get("models", [])]
    except Exception:
        return []


def call_ollama(model: str, prompt: str):
    payload = {
        "model": model,
        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ],
        "stream": False
    }

    response = requests.post(f"{OLLAMA_URL}/api/chat", json=payload)
    response.raise_for_status()

    data = response.json()
    return data["message"]["content"]


def analyze_idea_with_llm(idea: str, model: str):
    prompt = f"""
You are a research assistant.

User research idea:
{idea}

Your task:
1. Understand the idea.
2. Suggest possible research direction.
3. Mention possible novelty.
4. Mention what type of papers should be searched next.

Keep the answer short and clear.
"""
    return call_ollama(model, prompt)


def analyze_research_gaps(idea: str, papers: list, model: str):
    paper_text = ""

    for i, paper in enumerate(papers, start=1):
        paper_text += f"""
Paper {i}
Title: {paper.get("title")}
Authors: {", ".join(paper.get("authors", []))}
Published: {paper.get("published")}
Abstract: {paper.get("summary")}
Link: {paper.get("link")}
"""

    prompt = f"""
You are an expert research mentor.

User research idea:
{idea}

Related papers:
{paper_text}

Your task:
1. Summarize the common theme of these papers.
2. Identify research gaps.
3. Explain limitations in existing work.
4. Recommend one strong innovative research direction.
5. Suggest possible methodology.
6. Suggest a tentative paper title.

Keep the response structured and clear.
"""

    return call_ollama(model, prompt)
