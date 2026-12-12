"""Every knob of the voice agent in one place (all overridable from .env).

    STT_PROVIDER   openai | assemblyai          (who turns audio into text)
    TTS_PROVIDER   openai | cartesia            (who turns text into audio)
    LLM_MODEL      any LangChain "provider:model" string
    AGENT_MODE     cascade | s2s                (sandwich pipeline vs speech-to-speech)
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field

from dotenv import load_dotenv

load_dotenv()


def _env(name: str, default: str) -> str:
    return os.getenv(name) or default


@dataclass
class Settings:
    # --- architecture -------------------------------------------------------
    agent_mode: str = field(default_factory=lambda: _env("AGENT_MODE", "cascade"))

    # --- audio contract with the browser -----------------------------------
    input_sample_rate: int = 16_000   # mic -> server (PCM s16le mono)
    output_sample_rate: int = 24_000  # server -> speaker (PCM s16le mono)

    # --- STT ----------------------------------------------------------------
    stt_provider: str = field(default_factory=lambda: _env("STT_PROVIDER", "openai"))
    openai_stt_model: str = field(default_factory=lambda: _env("OPENAI_STT_MODEL", "gpt-4o-transcribe"))
    # server_vad = silence timer | semantic_vad[:low|medium|high|auto] = model decides if you finished your thought
    openai_turn_detection: str = field(default_factory=lambda: _env("OPENAI_TURN_DETECTION", "semantic_vad"))

    # --- LLM ----------------------------------------------------------------
    llm_model: str = field(default_factory=lambda: _env("LLM_MODEL", "openai:gpt-5.4-mini"))

    # --- TTS ----------------------------------------------------------------
    tts_provider: str = field(default_factory=lambda: _env("TTS_PROVIDER", "openai"))
    openai_tts_model: str = field(default_factory=lambda: _env("OPENAI_TTS_MODEL", "gpt-4o-mini-tts"))
    openai_tts_voice: str = field(default_factory=lambda: _env("OPENAI_TTS_VOICE", "coral"))
    cartesia_voice_id: str = field(default_factory=lambda: _env("CARTESIA_VOICE_ID", "db6b0ed5-d5d3-463d-ae85-518a07d3c2b4"))  # "Skylar"; the demo default f6ff7c0c… no longer exists
    cartesia_model: str = field(default_factory=lambda: _env("CARTESIA_MODEL", "sonic-3"))
    # sentence = speak each sentence as soon as it is complete (low latency)
    # full     = wait for the whole reply (what the official Python demo does)
    tts_chunking: str = field(default_factory=lambda: _env("TTS_CHUNKING", "sentence"))

    # --- speech-to-speech -----------------------------------------------------
    realtime_model: str = field(default_factory=lambda: _env("REALTIME_MODEL", "gpt-realtime"))
    realtime_voice: str = field(default_factory=lambda: _env("REALTIME_VOICE", "marin"))


settings = Settings()
