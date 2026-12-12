"""Generate the sample customer utterances used by the notebooks (OpenAI TTS -> 16 kHz WAV)."""
import os, wave
from pathlib import Path
import httpx, numpy as np
from dotenv import load_dotenv

load_dotenv()
OUT = Path(__file__).resolve().parent.parent / "assets" / "audio"
LINES = {
    "turn1_greeting": "Hi there! Can I get a turkey sandwich with swiss cheese, lettuce and mustard?",
    "turn2_add": "Actually, make that two of those. And add a ham sandwich with cheddar.",
    "turn3_confirm": "That's everything. Yes, please confirm my order.",
}

def tts_pcm24k(text: str, voice: str = "verse") -> np.ndarray:
    r = httpx.post(
        "https://api.openai.com/v1/audio/speech",
        headers={"Authorization": f"Bearer {os.environ['OPENAI_API_KEY']}"},
        json={"model": "gpt-4o-mini-tts", "voice": voice, "input": text, "response_format": "pcm"},
        timeout=60,
    )
    r.raise_for_status()
    return np.frombuffer(r.content, dtype=np.int16)

def resample(x: np.ndarray, src: int, dst: int) -> np.ndarray:
    n = int(len(x) * dst / src)
    return np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x).astype(np.int16)

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name, text in LINES.items():
        pcm16k = resample(tts_pcm24k(text), 24000, 16000)
        # pad 1.2 s of silence at the end so server-side VAD can detect end-of-turn
        pcm16k = np.concatenate([pcm16k, np.zeros(int(16000 * 1.2), np.int16)])
        with wave.open(str(OUT / f"{name}.wav"), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000); w.writeframes(pcm16k.tobytes())
        print(f"{name}.wav  {len(pcm16k)/16000:.2f}s  '{text}'")
