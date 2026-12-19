"""Reusable AI helpers for text, images, speech and voice.

Each one returns its result, or raises an exception the page can show.
"""

import json

import edge_tts
import streamlit as st
from google import genai
from google.genai import types
from groq import Groq

# If a model gets retired, change its name here.
GROQ_MODEL = "openai/gpt-oss-20b"
GEMINI_MODEL = "gemini-3.5-flash-lite"
SPEECH_MODEL = "whisper-large-v3"

# Use a voice that matches the language of the text.
VOICES = {
    "Telugu": "te-IN-ShrutiNeural",
    "Hindi": "hi-IN-SwaraNeural",
    "English": "en-IN-NeerjaNeural",
}


class MissingKey(ValueError):
    """An API key isn't set. The message is safe to show to the user."""


def get_key(name):
    """Read a key from st.secrets, with a clear error if it isn't set."""
    try:
        key = st.secrets[name]
    except (KeyError, FileNotFoundError):
        key = ""
    if not key or key.startswith("paste-"):
        raise MissingKey(
            f"{name} is missing. Add it to .streamlit/secrets.toml, "
            "or under Settings > Secrets on Streamlit Cloud."
        )
    return key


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


def _parse_json(text):
    """Parse a JSON object from a model reply, tolerating code fences."""
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end < 0:
        raise RuntimeError("The AI reply was not readable. Please try again.")
    try:
        return json.loads(text[start : end + 1])
    except json.JSONDecodeError as e:
        raise RuntimeError("The AI reply was not readable. Please try again.") from e


def ask_groq_json(prompt, system):
    """Send text to Groq and return the reply as a dict."""
    client = Groq(api_key=get_key("GROQ_API_KEY"), timeout=20, max_retries=0)
    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": prompt},
        ],
        temperature=0,
        reasoning_effort="low",
        response_format={"type": "json_object"},
    )
    return _parse_json(response.choices[0].message.content or "")


def ask_text_json(prompt, system):
    """Read text with Gemini. If Gemini fails or hits a limit, use Groq."""
    try:
        return ask_gemini_text_json(prompt, system)
    except Exception as gemini_error:
        try:
            return ask_groq_json(prompt, system)
        except Exception as groq_error:
            if isinstance(gemini_error, MissingKey):
                raise gemini_error
            raise RuntimeError(
                "Both AI services are busy or unavailable. Please try again in a minute."
            ) from ExceptionGroup("AI errors", [gemini_error, groq_error])


def _ask_gemini(contents, system=None):
    """Send text or an image to Gemini and return the reply as a dict."""
    client = genai.Client(
        api_key=get_key("GEMINI_API_KEY"),
        http_options=types.HttpOptions(timeout=20_000),  # milliseconds
    )
    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=contents,
        config=types.GenerateContentConfig(
            system_instruction=system, temperature=0, response_mime_type="application/json"
        ),
    )
    return _parse_json(response.text or "")


def ask_gemini_text_json(prompt, system):
    """Read text with Gemini."""
    return _ask_gemini(prompt, system)


def ask_gemini_json(image_bytes, mime_type, prompt):
    """Read an image with Gemini."""
    return _ask_gemini([types.Part.from_bytes(data=image_bytes, mime_type=mime_type), prompt])


def transcribe(audio_bytes, language_code):
    """Turn recorded speech into text with Groq. Returns "" if nothing was said."""
    client = Groq(api_key=get_key("GROQ_API_KEY"), timeout=60)
    result = client.audio.transcriptions.create(
        file=("story.wav", audio_bytes), model=SPEECH_MODEL, language=language_code
    )
    return result.text.strip()
