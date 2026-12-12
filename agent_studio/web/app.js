// Agent Studio: what the page does, in four parts.
//   1. CONNECT to the server (a WebSocket: the line stays open)
//   2. SEND VOICE: from the microphone, or from a recorded customer
//   3. SHOW every message the server sends back
//   4. PLAY the agent's voice
// (ui.js only draws things on the page; mic.js is the microphone.)

import { startMicrophone, stopMicrophone } from "./mic.js";
import * as ui from "./ui.js";

// ============================================================ 1. CONNECT
let socket = null;

function connect() {
  ui.reset();
  socket = new WebSocket(`ws://${location.host}/ws`);
  socket.onmessage = (m) => show(JSON.parse(m.data));   // part 3 handles every message
  socket.onclose = () => { stopMicrophone(); ui.callEnded(); };
  return new Promise((ready) => (socket.onopen = () => { ui.callStarted(); ready(); }));
}

function hangUp() {
  socket?.close();
}

// ============================================================ 2. SEND VOICE
function sendPiece(piece) {                       // piece = 3,200 bytes = 0.1 s of voice
  if (socket?.readyState !== WebSocket.OPEN) return;
  socket.send(piece);
  ui.pieceSent(piece);
}

// 2a. From the microphone: every 0.1 s, send the newest piece.
async function talk() {
  await connect();
  await startMicrophone(sendPiece);
  ui.note("You are talking to the agent (use headphones)");
}

// 2b. From a recording: the demo customer's three sentences.
const CUSTOMER = ["turn1_greeting.wav", "turn2_add.wav", "turn3_confirm.wav"];
const wait = (ms) => new Promise((r) => setTimeout(r, ms));

async function playDemoCustomer() {
  await connect();
  const call = socket;                                       // this demo belongs to this call only
  const over = () => socket !== call || call.readyState !== WebSocket.OPEN;   // hung up or reset?
  for (const [i, file] of CUSTOMER.entries()) {
    if (over()) return;
    ui.note(`Customer, sentence ${i + 1} of ${CUSTOMER.length}`);
    turnDone = spoke = false;
    const wav = await (await fetch(`/audio/${file}`)).arrayBuffer();
    const voice = wav.slice(44);                           // skip the 44-byte WAV header
    for (let at = 0; at < voice.byteLength; at += 3200) {  // a piece every 0.1 s, like a live mic
      const piece = voice.slice(at, at + 3200);
      sendPiece(piece);
      playVoice(piece, 16000, "customer");                 // so the room hears the customer too
      await wait(100);
      if (over()) return;                                  // stop at once on hang up / reset
    }
    while (!agentHasFinished()) {                          // a real mic keeps sending: silence
      sendPiece(new ArrayBuffer(3200));
      await wait(100);
      if (over()) return;
    }
  }
  await wait(1500);
  if (!over()) hangUp();
}

// ============================================================ 3. SHOW each message
let turnDone = false, spoke = false;                      // reply written? its voice arrived?

function show(msg) {
  ui.logRow(msg);                                          // the raw event list on the right
  switch (msg.type) {
    case "stt_chunk":   ui.heardSoFar(msg.transcript); break;                   // LISTEN: a guess
    case "stt_output":  ui.heardFinal(msg.transcript, msg.ms); turnDone = spoke = false; break;  // LISTEN: final
    case "tool_call":   ui.toolCall(msg.name, msg.args); break;                // THINK used a tool
    case "tool_result": ui.toolResult(msg.result); break;                      // what the tool answered
    case "agent_chunk": ui.replyPiece(msg.text, msg.ms); break;               // THINK: a few words
    case "agent_end":   ui.replyDone(); turnDone = true; break;               // THINK: reply complete
    case "tts_chunk":   ui.voicePiece(msg.ms, playVoice(msg.audio, 24000, "agent")); spoke = true; whenQuiet(); break;  // SPEAK
    case "order":       ui.drawOrder(msg.order); break;                         // the database changed
    case "cost":        ui.drawCost(msg); break;                                // what this call has cost
  }
}

// ============================================================ 4. PLAY the agent's voice
// Each piece is queued right after the previous one, so the speech is smooth.
const speaker = new AudioContext();
const queueEnd = { agent: 0, customer: 0 };
const playing = new Set();                                  // so Reset can stop every sound at once

function playVoice(data, rate, who) {
  const bytes = typeof data === "string" ? Uint8Array.from(atob(data), (c) => c.charCodeAt(0)).buffer : data;
  const numbers = new Int16Array(bytes);                   // 16-bit measurements
  if (!numbers.length) return 0;
  const sound = speaker.createBuffer(1, numbers.length, rate);
  sound.getChannelData(0).set(Array.from(numbers, (n) => n / 32768));
  const player = speaker.createBufferSource();
  player.buffer = sound;
  player.connect(speaker.destination);
  const startAt = Math.max(queueEnd[who], speaker.currentTime + 0.05);
  player.start(startAt);
  playing.add(player); player.onended = () => playing.delete(player);
  queueEnd[who] = startAt + sound.duration;
  return sound.duration;
}

let quiet = null;
function whenQuiet() {                                      // after the last voice piece has played: "your turn"
  clearTimeout(quiet);
  quiet = setTimeout(ui.yourTurn, (queueEnd.agent - speaker.currentTime) * 1000 + 400);
}

function agentHasFinished() {                               // reply written, its voice arrived, and fully played
  return turnDone && spoke && speaker.currentTime > queueEnd.agent + 1;
}

// ============================================================ the shop's menu and order (from the database)
fetch("/shop").then((r) => r.json()).then((shop) => { ui.drawMenu(shop.menu); ui.drawTools(shop.tools); ui.drawOrder(shop.order); });

// ============================================================ the buttons
document.getElementById("demo").onclick = () => { speaker.resume(); playDemoCustomer(); };
document.getElementById("talk").onclick = () => { speaker.resume(); talk(); };
document.getElementById("hangup").onclick = hangUp;
document.getElementById("reset").onclick = async () => {      // start again from scratch
  if (socket && socket.readyState <= WebSocket.OPEN) {          // in a call? hang up and wait for it to close
    await new Promise((closed) => { socket.addEventListener("close", closed, { once: true }); hangUp(); });
  }
  playing.forEach((p) => p.stop()); playing.clear();       // silence anything still queued
  queueEnd.agent = queueEnd.customer = 0; turnDone = false; clearTimeout(quiet);
  const shop = await (await fetch("/reset", { method: "POST" })).json();
  ui.freshStart(); ui.drawTools(shop.tools); ui.drawOrder(shop.order);
};
