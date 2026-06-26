import streamlit as st
import requests

BACKEND_URL = "http://localhost:8000"

st.set_page_config(
    page_title="Research Paper Writer AI",
    page_icon="📄",
    layout="wide"
)

st.title("📄 Research Paper Writer AI")
st.write("Research idea → paper search → automatic gap analysis")

# -----------------------------
# Session state
# -----------------------------
if "papers" not in st.session_state:
    st.session_state.papers = []

if "gap_analysis" not in st.session_state:
    st.session_state.gap_analysis = ""

if "idea_input" not in st.session_state:
    st.session_state.idea_input = ""

# -----------------------------
# Load Ollama models
# -----------------------------
try:
    model_response = requests.get(f"{BACKEND_URL}/models")
    models = model_response.json().get("models", [])
except:
    models = []

if not models:
    st.error("No Ollama models found. Please make sure Ollama is running.")
    st.stop()

selected_model = st.selectbox(
    "Select offline LLM model:",
    models
)

st.divider()

# -----------------------------
# Research idea
# -----------------------------
st.subheader("1️⃣ Enter Research Idea")

idea = st.text_area(
    "Enter your research idea:",
    height=150,
    placeholder="Example: Offline LLM based research paper writing assistant using RAG...",
    key="idea_input"
)

# Ye idea ko screen par visible rakhega
if st.session_state.idea_input.strip():
    with st.expander("📌 Current Research Idea", expanded=True):
        st.write(st.session_state.idea_input)

if st.button("Analyze Idea"):
    if not st.session_state.idea_input.strip():
        st.warning("Please enter a research idea first.")
    else:
        with st.spinner("Analyzing idea using offline LLM..."):
            try:
                response = requests.post(
                    f"{BACKEND_URL}/analyze-idea",
                    json={
                        "idea": st.session_state.idea_input,
                        "model": selected_model
                    }
                )

                if response.status_code == 200:
                    data = response.json()
                    st.success("Idea analyzed successfully!")
                    st.subheader("LLM Response")
                    st.write(data["response"])
                else:
                    st.error("Backend returned an error.")

            except requests.exceptions.ConnectionError:
                st.error("Backend is not running.")

st.divider()

# -----------------------------
# Search papers + auto gap analysis
# -----------------------------
st.subheader("2️⃣ Search Papers and Automatically Analyze Gaps")

paper_query = st.text_input(
    "Enter topic for paper search:",
    placeholder="Example: retrieval augmented generation for large language models"
)

max_papers = st.slider("Number of papers:", 1, 10, 5)

if st.button("Search Papers"):
    if not st.session_state.idea_input.strip():
        st.warning("Please enter your research idea first.")
    elif not paper_query.strip():
        st.warning("Please enter a search topic.")
    else:
        try:
            # Step 1: Search papers
            with st.spinner("Searching papers from arXiv..."):
                search_response = requests.post(
                    f"{BACKEND_URL}/search-papers",
                    json={
                        "query": paper_query,
                        "max_results": max_papers
                    }
                )

            if search_response.status_code == 200:
                search_data = search_response.json()
                st.session_state.papers = search_data["papers"]

                st.success(f"Found {search_data['total']} papers")

                # Step 2: Automatically analyze gaps
                with st.spinner("Automatically analyzing research gaps..."):
                    gap_response = requests.post(
                        f"{BACKEND_URL}/analyze-gaps",
                        json={
                            "idea": st.session_state.idea_input,
                            "model": selected_model,
                            "papers": st.session_state.papers
                        }
                    )

                if gap_response.status_code == 200:
                    gap_data = gap_response.json()
                    st.session_state.gap_analysis = gap_data["gap_analysis"]
                    st.success("Gap analysis completed automatically!")
                else:
                    st.error("Gap analysis failed.")

            else:
                st.error("Paper search failed.")

        except requests.exceptions.ConnectionError:
            st.error("Backend is not running.")

# -----------------------------
# Display searched papers
# -----------------------------
if st.session_state.papers:
    st.divider()
    st.subheader("📚 Searched Papers")

    for i, paper in enumerate(st.session_state.papers, start=1):
        with st.expander(f"{i}. {paper['title']}"):
            st.write("**Authors:**", ", ".join(paper["authors"]))
            st.write("**Published:**", paper["published"])
            st.write("**Link:**", paper["link"])
            st.write("**Abstract:**")
            st.write(paper["summary"])

# -----------------------------
# Display gap analysis
# -----------------------------
if st.session_state.gap_analysis:
    st.divider()
    st.subheader("🧠 Automatic Research Gap Analysis")
    st.write(st.session_state.gap_analysis)
