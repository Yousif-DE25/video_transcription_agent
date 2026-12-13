import os
import requests
import streamlit as st

# Adressen till FastAPI
API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")

st.title("Transkriberingsassistenten")
st.write(
    "Ställ frågor om videor inom data engineering!"
)

videos = requests.get(f"{API_URL}/videos", timeout=30).json()

# Sidopanel
with st.sidebar:
    st.header(f"Videor ({len(videos)})")
    for name in videos:
        st.write(f"- {name}")

chat_tab, metadata_tab = st.tabs(["Chatt", "Beskrivning och taggar"])

# Första sidan: ställa frågor om videorna
with chat_tab: 
    with st.form("chat"):
        question = st.text_input("Fråga om videosen")
        ask = st.form_submit_button("Fråga")

# LLM-generated code
    if ask and question:
        with st.spinner("Söker bland transkripten."):
            response = requests.post(
                f"{API_URL}/chat", json={"question": question}, timeout=300
            )
            response.raise_for_status() # Om API:et misslyckas
        st.markdown(response.json()["answer"])

# Andra sidan: skapa YouTube "texter" för videon
with metadata_tab: 
    video = st.selectbox("Välj video ↓", videos)

# LLM-generated code
    if st.button("Skapa"): 
        with st.spinner("Skriver"):
            response = requests.post(
                f"{API_URL}/metadata", json={"video": video}, timeout=300
            )
            response.raise_for_status()
        result = response.json()
        st.subheader("Beskrivning")
        st.markdown(result["description"])
        st.subheader("Taggar")
        st.code(result["tags"], language=None, wrap_lines=True)