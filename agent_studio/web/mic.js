// The microphone: calls onPiece(bytes) every 0.1 s with 3,200 bytes of voice.

let stream = null, audio = null;

export async function startMicrophone(onPiece) {
  stream = await navigator.mediaDevices.getUserMedia({
    audio: { channelCount: 1, echoCancellation: true, noiseSuppression: true },
  });
  audio = new AudioContext();
  await audio.audioWorklet.addModule("mic-worklet.js");          // cuts the sound into pieces
  const pieces = new AudioWorkletNode(audio, "voice-pieces");
  pieces.port.onmessage = (m) => onPiece(m.data);                // each piece goes to onPiece
  audio.createMediaStreamSource(stream).connect(pieces);
}

export function stopMicrophone() {
  stream?.getTracks().forEach((t) => t.stop());
  audio?.close();
  stream = audio = null;
}
