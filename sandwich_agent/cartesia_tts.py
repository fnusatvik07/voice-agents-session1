"""
Cartesia Text-to-Speech Streaming

Python implementation of Cartesia's Sonic streaming TTS API.
Converts text to PCM audio in real-time using WebSocket streaming.

Input: Text strings
Output: TTS events (tts_chunk for audio chunks)
"""

import asyncio
import base64
import contextlib
import json
import os
import time
from typing import AsyncIterator, Literal, Optional

import websockets
from websockets.client import WebSocketClientProtocol

from events import TTSChunkEvent


class CartesiaTTS:
    _ws: Optional[WebSocketClientProtocol]
    _connection_signal: asyncio.Event
    _close_signal: asyncio.Event

    def __init__(
        self,
        api_key: Optional[str] = None,
        voice_id: str = "db6b0ed5-d5d3-463d-ae85-518a07d3c2b4",  # ENHANCED: the old default voice no longer exists
        model_id: str = "sonic-3",
        sample_rate: int = 24000,
        encoding: Literal[
            "pcm_s16le", "pcm_f32le", "pcm_mulaw", "pcm_alaw"
        ] = "pcm_s16le",
        language: str = "en",
        cartesia_version: str = "2025-04-16",
    ):
        self.api_key = api_key or os.getenv("CARTESIA_API_KEY")
        if not self.api_key:
            raise ValueError("Cartesia API key is required")

        self.voice_id = voice_id
        self.model_id = model_id
        self.sample_rate = sample_rate
        self.encoding = encoding
        self.language = language
        self.cartesia_version = cartesia_version
        self._ws = None
        self._connection_signal = asyncio.Event()
        self._close_signal = asyncio.Event()
        self._context_counter = 0
        self._context_id: Optional[str] = None  # ENHANCED: one context per reply

    def _generate_context_id(self) -> str:
        """
        Generate a valid context_id for Cartesia.
        Context IDs must only contain alphanumeric characters, underscores, and hyphens.
        """
        timestamp = int(time.time() * 1000)
        counter = self._context_counter
        self._context_counter += 1
        return f"ctx_{timestamp}_{counter}"

    async def send_text(self, text: Optional[str]) -> None:
        if text is None:
            return

        if not text.strip():
            return

        ws = await self._ensure_connection()

        payload = {
            "model_id": self.model_id,
            "transcript": text,
            "voice": {
                "mode": "id",
                "id": self.voice_id,
            },
            "output_format": {
                "container": "raw",
                "encoding": self.encoding,
                "sample_rate": self.sample_rate,
            },
            "language": self.language,
            # ENHANCED: all sentences of one reply share ONE context and say
            # "continue": True, so Cartesia speaks them in order with natural flow.
            "context_id": self._current_context(),
            "continue": True,
        }
        payload["transcript"] = text.strip() + " "
        await ws.send(json.dumps(payload))

    def _current_context(self) -> str:
        """ENHANCED: reuse the same context id until the reply is finished."""
        if self._context_id is None:
            self._context_id = self._generate_context_id()
        return self._context_id

    async def end_turn(self) -> None:
        """ENHANCED: tell Cartesia this reply is complete (no more sentences coming)."""
        if self._ws is not None and self._context_id is not None:
            await self._ws.send(json.dumps({
                "model_id": self.model_id, "transcript": "", "continue": False,
                "context_id": self._context_id, "voice": {"mode": "id", "id": self.voice_id},
                "output_format": {"container": "raw", "encoding": self.encoding, "sample_rate": self.sample_rate},
                "language": self.language,
            }))
        self._context_id = None

    async def receive_events(self) -> AsyncIterator[TTSChunkEvent]:
        while not self._close_signal.is_set():
            _, pending = await asyncio.wait(
                [
                    asyncio.create_task(self._close_signal.wait()),
                    asyncio.create_task(self._connection_signal.wait()),
                ],
                return_when=asyncio.FIRST_COMPLETED,
            )

            with contextlib.suppress(asyncio.CancelledError):
                for task in pending:
                    task.cancel()

            if self._close_signal.is_set():
                break

            if self._ws and self._ws.close_code is None:
                self._connection_signal.clear()
                try:
                    async for raw_message in self._ws:
                        try:
                            message = json.loads(raw_message)
                            if "data" in message and message["data"] is not None:
                                audio_chunk = base64.b64decode(message["data"])
                                if audio_chunk:
                                    yield TTSChunkEvent.create(audio_chunk)
                            if message.get("done"):
                                continue  # ENHANCED: one reply is done; keep the line open for the next
                            if "error" in message and message["error"]:
                                print(f"[DEBUG] Cartesia error: {message['error']}")
                                break
                        except json.JSONDecodeError as e:
                            print(f"[DEBUG] Cartesia JSON decode error: {e}")
                            continue
                except websockets.exceptions.ConnectionClosed:
                    print("Cartesia: WebSocket connection closed")
                finally:
                    if self._ws and self._ws.close_code is None:
                        await self._ws.close()
                    self._ws = None

    async def close(self) -> None:
        if self._ws and self._ws.close_code is None:
            await self._ws.close()
        self._ws = None
        self._close_signal.set()

    async def _ensure_connection(self) -> WebSocketClientProtocol:
        if self._close_signal.is_set():
            raise RuntimeError(
                "CartesiaTTS tried establishing a connection after it was closed"
            )
        if self._ws and self._ws.close_code is None:
            return self._ws

        url = (
            f"wss://api.cartesia.ai/tts/websocket"
            f"?api_key={self.api_key}&cartesia_version={self.cartesia_version}"
        )
        self._ws = await websockets.connect(url)

        self._connection_signal.set()
        return self._ws
