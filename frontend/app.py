import os
import requests
import streamlit as st

st.set_page_config(page_title="Transkriberingsassistenten")

# Adressen till FastAPI
API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")

st.title("Transkriberingsassistenten")
st.write(
    "Ställ frågor om data engineering, som Python, SQL, Docker med mera! "
    "Svaren hämtas från utbildningsvideor."
)

chat_tab, metadata_tab = st.tabs(["Chatt", "Beskrivning och taggar"])

# Första sidan: Ställa frågor om data engineering, med svar från videorna
with chat_tab:
    # Spara konversationen för att de inte ska försvinna
    if "messages" not in st.session_state:
        st.session_state.messages = []

# LLM-generated code
        # Knapp som rensar chatten
    if st.button("🗑️ Rensa chatt"):
        st.session_state.messages = []

    # Visar tidigare de meddelanden
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

# LLM-generated code
    # Chattrutan
    question = st.chat_input("Till exempel: Hur bygger man en Docker-container?")
    if question:
        # Tar med de senaste 6 meddelandena för att förstå följdfrågor
        history = "\n".join(
            f"{m['role']}: {m['content']}" for m in st.session_state.messages[-6:]
        )
        prompt = (
            f"Previous conversation:\n{history}\n\nNew question: {question}"
            if history
            else question
        )

        st.session_state.messages.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):
            with st.spinner("Söker transkriptioner..."):
                response = requests.post(
                    f"{API_URL}/chat", json={"question": prompt}, timeout=300
                )
                response.raise_for_status()  # Om API:et misslyckas
            answer = response.json()["answer"]
            st.markdown(answer)
        st.session_state.messages.append({"role": "assistant", "content": answer})


# Andra sidan: Skapa "texter" för videon
with metadata_tab:
    videos = requests.get(f"{API_URL}/videos", timeout=30).json()
    response.raise_for_status()  # Tydligt fel om backend inte är redo
    videos = response.json()
    video = st.selectbox("Välj video ↓", videos)
# LLM-generated code
    if st.button("Skapa"):
        with st.spinner("Skriver..."):
            response = requests.post(
                f"{API_URL}/metadata", json={"video": video}, timeout=300
            )
            response.raise_for_status()
        result = response.json()
        st.subheader("Beskrivning")
        st.markdown(result["description"])
        st.subheader("Taggar")
        st.code(result["tags"], language=None, wrap_lines=True)