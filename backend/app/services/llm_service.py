import requests

OLLAMA_URL = "http://localhost:11434"


def get_available_models():
    try:
        response = requests.get(f"{OLLAMA_URL}/api/tags")
        response.raise_for_status()
        data = response.json()

        models = []
        for model in data.get("models", []):
            models.append(model["name"])

        return models

    except Exception as e:
        return []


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
