import requests
import xml.etree.ElementTree as ET


ARXIV_API_URL = "http://export.arxiv.org/api/query"


def search_arxiv_papers(query: str, max_results: int = 5):
    params = {
        "search_query": f"all:{query}",
        "start": 0,
        "max_results": max_results,
        "sortBy": "relevance",
        "sortOrder": "descending"
    }

    response = requests.get(ARXIV_API_URL, params=params)
    response.raise_for_status()

    root = ET.fromstring(response.text)

    namespace = {
        "atom": "http://www.w3.org/2005/Atom",
        "arxiv": "http://arxiv.org/schemas/atom"
    }

    papers = []

    for entry in root.findall("atom:entry", namespace):
        title = entry.find("atom:title", namespace).text.strip()
        summary = entry.find("atom:summary", namespace).text.strip()
        published = entry.find("atom:published", namespace).text.strip()
        link = entry.find("atom:id", namespace).text.strip()

        authors = []
        for author in entry.findall("atom:author", namespace):
            name = author.find("atom:name", namespace).text
            authors.append(name)

        papers.append({
            "title": title,
            "authors": authors,
            "summary": summary,
            "published": published,
            "link": link
        })

    return papers
