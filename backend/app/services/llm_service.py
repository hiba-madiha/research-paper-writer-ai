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
4. Recommend five strong innovative research directions.
5. Suggest possible methodology for each of these directions.
6. Suggest a tentative paper title for all five of these ideas.

Keep the response structured and clear.
"""

    return call_ollama(model, prompt)
    
 
 
 
 
 
def discuss_research_direction(
    idea: str,
    gap_analysis: str,
    user_message: str,
    chat_history: list,
    model: str
):
    history_text = ""

    for msg in chat_history:
        role = msg.get("role", "user")
        content = msg.get("content", "")
        history_text += f"{role.upper()}: {content}\n"

    prompt = f"""
You are an expert research mentor.

Research Idea:
{idea}

Gap Analysis:
{gap_analysis}

Previous Discussion:
{history_text}

User's New Message:
{user_message}

Your task:
- Discuss the research direction with the user.
- Improve the idea.
- Ask useful questions if needed.
- Suggest methodology, novelty, experiments, datasets, and evaluation.
- Keep answer clear and helpful.
"""

    return call_ollama(model, prompt)


def summarize_research_discussion(
    idea: str,
    gap_analysis: str,
    chat_history: list,
    model: str
):
    history_text = ""

    for msg in chat_history:
        role = msg.get("role", "user")
        content = msg.get("content", "")
        history_text += f"{role.upper()}: {content}\n"

    prompt = f"""
You are a research paper planning assistant.

Research Idea:
{idea}

Gap Analysis:
{gap_analysis}

Full Discussion:
{history_text}

Create a clean final research plan with these sections:

1. Final Research Title
2. Research Problem
3. Research Gap
4. Proposed Solution
5. Novelty
6. Methodology
7. Expected Contributions
8. Possible Experiments
9. Evaluation Metrics
10. Final Paper Outline

Make it structured and ready for user approval.
"""

    return call_ollama(model, prompt)
    
    
    

def generate_ieee_research_paper(
    approved_plan: str,
    idea: str,
    gap_analysis: str,
    papers: list,
    model: str
):
    references_text = ""

    for i, paper in enumerate(papers, start=1):
        references_text += f"""
[{i}]
Title: {paper.get("title")}
Authors: {", ".join(paper.get("authors", []))}
Published: {paper.get("published")}
Link: {paper.get("link")}
Abstract: {paper.get("summary")}
"""

    prompt = f"""
You are an expert academic research paper writer.

Write a complete IEEE-style research paper based on the approved research plan.

User Research Idea:
{idea}

Research Gap Analysis:
{gap_analysis}

Approved Final Research Plan:
{approved_plan}

Related Papers:
{references_text}

Write the paper in IEEE-style structure with these sections:

Title
Abstract
Keywords
I. Introduction
II. Related Work
III. Problem Statement
IV. Proposed Methodology
V. System Architecture
VI. Experimental Setup
VII. Expected Results and Discussion
VIII. Conclusion
References

Important rules:
- Use formal academic language.
- Do not invent fake exact results.
- If real experiments are not available, write expected results carefully.
- Use the given related papers in the References section.
- Keep references in IEEE-like numbered format.
- Make the paper detailed and well structured.
"""

    return call_ollama(model, prompt)
