// Runs inside the browser's audio engine. It receives the microphone's sound
// (usually 48,000 measurements per second), keeps 16,000 per second, turns each
// into a 16-bit number, and hands out a piece every 1,600 measurements = 0.1 s.

class VoicePieces extends AudioWorkletProcessor {
  constructor() {
    super();
    this.step = sampleRate / 16000;   // e.g. 48,000 / 16,000 = keep every 3rd measurement
    this.next = 0;
    this.piece = new Int16Array(1600);
    this.filled = 0;
  }

  process(inputs) {
    const sound = inputs[0][0];        // this moment's measurements, numbers between -1 and 1
    if (!sound) return true;
    for (; this.next < sound.length; this.next += this.step) {
      this.piece[this.filled++] = Math.max(-1, Math.min(1, sound[Math.floor(this.next)])) * 32767;
      if (this.filled === 1600) {      // 0.1 s collected: hand the piece out
        this.port.postMessage(this.piece.buffer.slice(0));
        this.filled = 0;
      }
    }
    this.next -= sound.length;
    return true;
  }
}

registerProcessor("voice-pieces", VoicePieces);
