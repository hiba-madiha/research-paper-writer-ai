import streamlit as st
import requests

st.set_page_config(
    page_title="Research Paper Writer AI",
    page_icon="📄",
    layout="wide"
)

st.title("📄 Research Paper Writer AI")
st.write("Enter your research idea. The AI will later search papers, find gaps, and suggest solutions.")

idea = st.text_area(
    "Enter your research idea:",
    height=150,
    placeholder="Example: Offline LLM based research paper writing assistant using RAG..."
)

if st.button("Analyze Idea"):
    if not idea.strip():
        st.warning("Please enter a research idea first.")
    else:
        try:
            response = requests.post(
                "http://localhost:8000/analyze-idea",
                json={"idea": idea}
            )

            if response.status_code == 200:
                data = response.json()
                st.success("Idea sent to backend successfully!")
                st.subheader("Backend Response")
                st.write(data["response"])
            else:
                st.error("Backend returned an error.")

        except requests.exceptions.ConnectionError:
            st.error("Backend is not running. Please start FastAPI first.")
