import os
import json
import subprocess
from flask import Flask, request, jsonify
from groq import Groq

# Optional ElevenLabs
try:
    from elevenlabs import generate, save, set_api_key
    ELEVEN_AVAILABLE = True
except:
    ELEVEN_AVAILABLE = False

# -----------------------------
# Config
# -----------------------------
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
if not GROQ_API_KEY:
    raise RuntimeError("Set API key: export GROQ_API_KEY=your_key")

MODEL = "llama-3.1-8b-instant"

client = Groq(api_key=GROQ_API_KEY)
app = Flask(__name__)

ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")
if ELEVEN_AVAILABLE and ELEVENLABS_API_KEY:
    set_api_key(ELEVENLABS_API_KEY)

# -----------------------------
# Language detection
# -----------------------------
def detect_language(text):
    for ch in text:
        if '\u0C00' <= ch <= '\u0C7F':
            return "te"  # Telugu
        if '\u0900' <= ch <= '\u097F':
            return "hi"  # Hindi
    return "en"

# -----------------------------
# AI Endpoint
# -----------------------------
@app.route("/ask", methods=["POST"])
def ask():
    text = request.json.get("text", "")

    prompt = f"""
You are a robot brain.

Rules:
- Reply in SAME language as user (English / Telugu / Hindi)
- Reply ONLY in JSON

Format:
{{
  "speech": "...",
  "command": "MOVE_FORWARD | MOVE_BACKWARD | TURN_LEFT | TURN_RIGHT | STOP | CAMERA | NONE"
}}

User: {text}
"""

    try:
        chat = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.6
        )

        raw = chat.choices[0].message.content.strip()
        data = json.loads(raw)

        speech = data.get("speech", "Hello")
        command = data.get("command", "NONE")

    except Exception as e:
        print("AI error:", e)
        speech = "Sorry, something went wrong"
        command = "NONE"

    # -----------------------------
    # Auto-switch TTS
    # -----------------------------
    lang = detect_language(speech)

    try:
        # English & Hindi → ElevenLabs
        if lang in ["en", "hi"] and ELEVEN_AVAILABLE and ELEVENLABS_API_KEY:

            if lang == "en":
                voice = "Adam"     # or "Rachel"
            else:
                voice = "Arjun"   # Hindi

            audio = generate(
    text=speech,
    voice=voice,
    model="eleven_multilingual_v2",
    voice_settings={
        "stability": 0.35,
        "similarity_boost": 0.75
    }
)

            save(audio, "reply.wav")

        # Telugu → Edge-TTS
        else:
            if lang == "te":
                voice = "te-IN-MohanNeural"
            else:
                voice = "en-US-AvaMultilingualNeural"

            subprocess.run(
                [
                    "edge-tts",
                    "--text", speech,
                    "--voice", voice,
                    "--write-media", "reply.wav"
                ],
                check=True
            )

    except Exception as e:
        print("TTS error:", e)
        with open("reply.wav", "wb") as f:
            f.write(b"")


    return jsonify({
        "command": command,
        "audio_file": "reply.wav"
    })


if __name__ == "__main__":
    print("🤖 Robot AI server running at http://127.0.0.1:5000")
    app.run(port=5000)

