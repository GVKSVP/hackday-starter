import streamlit as st

from helpers import VOICES, ask_gemini, ask_groq, speak

st.set_page_config(page_title="Hackday Starter", page_icon="🚀")
st.title("🚀 Hackday Starter")

# Streamlit reruns this file on every click, so results are kept in
# st.session_state. API calls only happen inside a button.

st.header("1. Ask Groq")
question = st.text_area("Your text", placeholder="Say hello in Telugu")
if st.button("Send", disabled=not question.strip()):
    try:
        with st.spinner("Thinking..."):
            st.session_state["groq_reply"] = ask_groq(question)
    except Exception as e:
        st.error(f"Groq failed: {e}")
if "groq_reply" in st.session_state:
    st.write(st.session_state["groq_reply"])

st.header("2. Describe an image")
image = st.file_uploader("Upload an image", type=["jpg", "jpeg", "png", "webp"])
if image:
    st.image(image, width=300)
    if st.button("Describe"):
        try:
            with st.spinner("Looking..."):
                st.session_state["gemini_reply"] = ask_gemini(image.getvalue(), image.type)
        except Exception as e:
            st.error(f"Gemini failed: {e}")
if "gemini_reply" in st.session_state:
    st.write(st.session_state["gemini_reply"])

st.header("3. Listen")
language = st.selectbox("Voice", list(VOICES))
samples = {"Telugu": "నమస్కారం, మీరు ఎలా ఉన్నారు?", "Hindi": "नमस्ते, आप कैसे हैं?"}
texts = {
    "Sample sentence": samples[language],
    "Groq reply": st.session_state.get("groq_reply"),
    "Image description": st.session_state.get("gemini_reply"),
}
source = st.radio("Read aloud", [name for name, text in texts.items() if text])
if st.button("🔊 Listen"):
    try:
        with st.spinner("Making audio..."):
            st.audio(speak(texts[source], VOICES[language]), format="audio/mp3", autoplay=True)
    except Exception as e:
        st.error(f"Text to speech failed: {e}")
