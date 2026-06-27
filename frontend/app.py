import streamlit as st
import requests
from io import BytesIO
from docx import Document
import os


def create_docx_from_text(paper_text: str):
    doc = Document()

    doc.add_heading("Generated IEEE Research Paper", level=1)

    lines = paper_text.split("\n")

    for line in lines:
        line = line.strip()

        if not line:
            continue

        # Headings detect karne ke liye simple logic
        if (
            line.lower() in [
                "title",
                "abstract",
                "keywords",
                "references"
            ]
            or line.startswith("I.")
            or line.startswith("II.")
            or line.startswith("III.")
            or line.startswith("IV.")
            or line.startswith("V.")
            or line.startswith("VI.")
            or line.startswith("VII.")
            or line.startswith("VIII.")
        ):
            doc.add_heading(line, level=2)
        else:
            doc.add_paragraph(line)

    buffer = BytesIO()
    doc.save(buffer)
    buffer.seek(0)

    return buffer

#BACKEND_URL = "http://localhost:8000"

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")

st.set_page_config(
    page_title="Research Paper Writer AI",
    page_icon="📄",
    layout="wide"
)

st.title("📄 Research Paper Writer AI")
st.write("Research idea → paper search → automatic gap analysis → discussion")

# -----------------------------
# Session state
# -----------------------------
if "idea_input" not in st.session_state:
    st.session_state.idea_input = ""

if "idea_analysis" not in st.session_state:
    st.session_state.idea_analysis = ""

if "papers" not in st.session_state:
    st.session_state.papers = []

if "gap_analysis" not in st.session_state:
    st.session_state.gap_analysis = ""

if "discussion_messages" not in st.session_state:
    st.session_state.discussion_messages = []

if "discussion_summary" not in st.session_state:
    st.session_state.discussion_summary = ""
    
if "final_plan_text" not in st.session_state:
    st.session_state.final_plan_text = ""

if "approved_plan" not in st.session_state:
    st.session_state.approved_plan = ""
    
if "generated_paper" not in st.session_state:
    st.session_state.generated_paper = ""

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

# =========================================================
# 1. Research Idea Section
# =========================================================
st.divider()
st.subheader("1️⃣ Research Idea")

st.text_area(
    "Enter your research idea:",
    height=150,
    placeholder="Example: Offline LLM based research paper writing assistant using RAG...",
    key="idea_input"
)

if st.session_state.idea_input.strip():
    st.markdown("### 📌 Current Research Idea")
    st.info(st.session_state.idea_input)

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
                    st.session_state.idea_analysis = data["response"]
                    st.success("Idea analyzed successfully!")
                else:
                    st.error("Backend returned an error.")

            except requests.exceptions.ConnectionError:
                st.error("Backend is not running.")

if st.session_state.idea_analysis:
    st.markdown("### 🤖 Idea Analysis")
    st.write(st.session_state.idea_analysis)

# =========================================================
# 2. Search Papers Section
# =========================================================
st.divider()
st.subheader("2️⃣ Search Related Research Papers")

paper_query = st.text_input(
    "Enter topic for paper search:",
    placeholder="Example: retrieval augmented generation for large language models"
)

max_papers = st.slider("Number of papers:", 1, 10, 5)

if st.button("Search Papers + Auto Analyze Gaps"):
    if not st.session_state.idea_input.strip():
        st.warning("Please enter your research idea first.")
    elif not paper_query.strip():
        st.warning("Please enter a search topic.")
    else:
        try:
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

                # New search means old discussion should reset
                st.session_state.discussion_messages = []
                st.session_state.discussion_summary = ""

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

if st.session_state.papers:
    st.markdown("### 📚 Searched Papers")

    for i, paper in enumerate(st.session_state.papers, start=1):
        with st.expander(f"{i}. {paper['title']}"):
            st.write("**Authors:**", ", ".join(paper["authors"]))
            st.write("**Published:**", paper["published"])
            st.write("**Link:**", paper["link"])
            st.write("**Abstract:**")
            st.write(paper["summary"])

# =========================================================
# 3. Gap Analysis Section
# =========================================================
st.divider()
st.subheader("3️⃣ Automatic Research Gap Analysis")

if st.session_state.gap_analysis:
    st.write(st.session_state.gap_analysis)
else:
    st.info("Search papers first. Gap analysis will appear here automatically.")

# =========================================================
# 4. Discussion Section
# =========================================================
st.divider()
st.subheader("4️⃣ Discuss Research Direction")

if not st.session_state.gap_analysis:
    st.info("Discussion will be available after gap analysis.")
else:
    st.write("Discuss the research direction with the LLM before generating the final paper.")

    for msg in st.session_state.discussion_messages:
        if msg["role"] == "user":
            with st.chat_message("user"):
                st.write(msg["content"])
        else:
            with st.chat_message("assistant"):
                st.write(msg["content"])

    with st.form("discussion_form", clear_on_submit=True):
        user_message = st.text_area(
            "Write your message:",
            placeholder="Example: How can I make this idea more novel?",
            height=100
        )

        submitted = st.form_submit_button("Send Message")

    if submitted:
        if not user_message.strip():
            st.warning("Please write a message first.")
        else:
            st.session_state.discussion_messages.append({
                "role": "user",
                "content": user_message
            })

            with st.spinner("LLM is thinking..."):
                try:
                    response = requests.post(
                        f"{BACKEND_URL}/discussion-chat",
                        json={
                            "idea": st.session_state.idea_input,
                            "gap_analysis": st.session_state.gap_analysis,
                            "user_message": user_message,
                            "chat_history": st.session_state.discussion_messages,
                            "model": selected_model
                        }
                    )

                    if response.status_code == 200:
                        assistant_reply = response.json()["response"]

                        st.session_state.discussion_messages.append({
                            "role": "assistant",
                            "content": assistant_reply
                        })

                        st.rerun()
                    else:
                        st.error("Discussion failed.")

                except requests.exceptions.ConnectionError:
                    st.error("Backend is not running.")

    if st.button("Summarize Final Research Plan"):
        if not st.session_state.discussion_messages:
            st.warning("Please discuss something first.")
        else:
            with st.spinner("Summarizing discussion..."):
                try:
                    response = requests.post(
                        f"{BACKEND_URL}/summarize-discussion",
                        json={
                            "idea": st.session_state.idea_input,
                            "gap_analysis": st.session_state.gap_analysis,
                            "chat_history": st.session_state.discussion_messages,
                            "model": selected_model
                        }
                    )

                    if response.status_code == 200:
                        
                        summary = response.json()["summary"]

                        st.session_state.discussion_summary = summary
                        st.session_state.final_plan_text = summary
                        st.session_state.approved_plan = ""

                        st.success("Final research plan summarized!")
                    else:
                        st.error("Summary failed.")

                except requests.exceptions.ConnectionError:
                    st.error("Backend is not running.")

    if st.session_state.discussion_summary:
        st.markdown("### ✅ Final Research Plan Summary")
        st.write(st.session_state.discussion_summary)
        
        

# =========================================================
# 5. User Approval Section
# =========================================================
st.divider()
st.subheader("5️⃣ Edit and Approve Final Research Plan")

if not st.session_state.discussion_summary:
    st.info("First summarize the discussion. Then the editable final plan will appear here.")
else:
    st.write("Review the final research plan. You can edit it before approving.")

    st.text_area(
        "Editable Final Research Plan:",
        height=400,
        key="final_plan_text"
    )

    if st.button("Satisfied / Approve Final Plan"):
        if not st.session_state.final_plan_text.strip():
            st.warning("Final plan is empty.")
        else:
            st.session_state.approved_plan = st.session_state.final_plan_text
            st.success("Final research plan approved!")

if st.session_state.approved_plan:
    st.markdown("### ✅ Approved Research Plan")
    st.write(st.session_state.approved_plan)
    
    

# =========================================================
# 6. Generate IEEE Research Paper
# =========================================================
st.divider()
st.subheader("6️⃣ Generate IEEE Research Paper")

if not st.session_state.approved_plan:
    st.info("First approve the final research plan. Then you can generate the IEEE paper.")
else:
    st.write("Generate complete IEEE-style research paper from the approved plan.")

    if st.button("Generate IEEE Paper"):
        with st.spinner("Generating IEEE-style research paper..."):
            try:
                response = requests.post(
                    f"{BACKEND_URL}/generate-paper",
                    json={
                        "approved_plan": st.session_state.approved_plan,
                        "idea": st.session_state.idea_input,
                        "gap_analysis": st.session_state.gap_analysis,
                        "papers": st.session_state.papers,
                        "model": selected_model
                    }
                )

                if response.status_code == 200:
                    st.session_state.generated_paper = response.json()["paper"]
                    st.success("IEEE research paper generated successfully!")
                else:
                    st.error("Paper generation failed.")

            except requests.exceptions.ConnectionError:
                st.error("Backend is not running.")

if st.session_state.generated_paper:
    st.markdown("### 📄 Generated IEEE Research Paper")
    st.write(st.session_state.generated_paper)

    docx_file = create_docx_from_text(st.session_state.generated_paper)

    st.download_button(
        label="⬇️ Download Paper as DOCX",
        data=docx_file,
        file_name="generated_ieee_research_paper.docx",
        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    )
