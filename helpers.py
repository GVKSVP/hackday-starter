"""Reusable AI helpers: ask_groq, ask_gemini, speak.

Each one returns its result, or raises an exception the page can show.
"""

import edge_tts
import streamlit as st
from google import genai
from google.genai import types
from groq import Groq

# If a model gets retired, change its name here.
GROQ_MODEL = "openai/gpt-oss-20b"
GEMINI_MODEL = "gemini-3.5-flash-lite"

# Use a voice that matches the language of the text.
VOICES = {
    "Telugu": "te-IN-ShrutiNeural",
    "Hindi": "hi-IN-SwaraNeural",
}


def get_key(name):
    """Read a key from st.secrets, with a clear error if it isn't set."""
    try:
        key = st.secrets[name]
    except (KeyError, FileNotFoundError):
        key = ""
    if not key or key.startswith("paste-"):
        raise ValueError(
            f"{name} is missing. Add it to .streamlit/secrets.toml, "
            "or under Settings > Secrets on Streamlit Cloud."
        )
    return key


def ask_groq(prompt, system="You are a helpful assistant. Keep answers short."):
    """Send text to Groq and return the reply."""
    client = Groq(api_key=get_key("GROQ_API_KEY"), timeout=30)
    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": prompt},
        ],
    )
    reply = response.choices[0].message.content
    if not reply:
        raise RuntimeError("Groq returned an empty reply. Try again.")
    return reply


def ask_gemini(image_bytes, mime_type, prompt="Describe this image in 2-3 sentences."):
    """Send an image and a prompt to Gemini and return the reply."""
    client = genai.Client(api_key=get_key("GEMINI_API_KEY"))
    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=[types.Part.from_bytes(data=image_bytes, mime_type=mime_type), prompt],
    )
    if not response.text:
        raise RuntimeError("Gemini returned an empty reply. Try another image.")
    return response.text


def speak(text, voice=VOICES["Telugu"]):
    """Turn text into speech and return MP3 bytes. Needs no API key."""
    audio = b"".join(
        chunk["data"]
        for chunk in edge_tts.Communicate(text, voice).stream_sync()
        if chunk["type"] == "audio"
    )
    if not audio:
        raise RuntimeError("No audio came back. Does the voice match the text's language?")
    return audio
