// Everything that DRAWS on the page. app.js decides what happened; this file shows it.

const $ = (id) => document.getElementById(id);
const count = { pieces: 0, guesses: 0, finals: 0, tools: 0, words: 0, voice: 0, seconds: 0 };
let customerBubble = null, agentBubble = null, turn = null, turns = [], started = 0, clock = null;

// ---------------------------------------------------------------- light / dark
const saved = (() => { try { return localStorage.getItem("theme"); } catch { return null; } })();
setTheme(saved || "light");
$("theme").onclick = () => setTheme(document.documentElement.dataset.theme === "light" ? "dark" : "light");
function setTheme(name) {
  document.documentElement.dataset.theme = name;
  $("theme").textContent = name === "light" ? "☾" : "☀";
  try { localStorage.setItem("theme", name); } catch {}
}

// ---------------------------------------------------------------- the big "now" line
export function now(kind, text) {
  $("now").className = "now " + kind;
  $("now-text").textContent = text;
}

// ---------------------------------------------------------------- call start / end
export function reset() {
  for (const k in count) count[k] = 0;
  customerBubble = agentBubble = turn = null; turns = [];
  $("chat").innerHTML = ""; $("log").innerHTML = "";
  $("cost").innerHTML = '<p class="none">after the first reply</p>';
  document.querySelectorAll(".tl").forEach((t) => { t.classList.remove("used"); t.querySelector("em").textContent = ""; });
  drawCounts(); drawTimings();
}
export function callStarted() {
  status("live", "Live · WebSocket open");
  now("", "Connected. Waiting for the caller to speak…");
  started = performance.now();
  clock = setInterval(() => ($("clock").textContent = ((performance.now() - started) / 1000).toFixed(1) + " s"), 100);
  setButtons(true);
}
export function freshStart() {                       // after Reset: everything back to the beginning
  reset(); lastClosed = null; clearInterval(clock);
  $("clock").textContent = "0.0 s"; $("first-sound").textContent = "–";
  ["listen-live", "think-live", "speak-live"].forEach((id, i) =>
    ($(id).textContent = ["AssemblyAI · speech → text", "LLM + 12 tools + database", "Cartesia · text → speech"][i]));
  $("chat").innerHTML = `<div class="empty"><p><b>Fresh start.</b> The shop is empty and the next order is #1.</p>
    <p class="try">Press <b>🎤 Talk to it</b> or <b>▶ Demo customer</b>.</p></div>`;
  now("", "Fresh start: press 🎤 Talk to it, or ▶ Demo customer");
}
export function callEnded() {
  status("", "Not connected"); now("", "Call ended"); clearInterval(clock); setButtons(false);
}
export function note(text) {
  const d = document.createElement("div"); d.className = "note"; d.textContent = text; add(d);
}

// ---------------------------------------------------------------- LISTEN
export function pieceSent(piece) {
  count.pieces++;
  const loud = loudness(new Int16Array(piece));
  $("meter-in").style.width = Math.round(loud * 100) + "%";
  if (loud > 0.02) { glow("browser"); travel("wire-0", "blue"); }
  drawCounts();
}
export function heardSoFar(text) {
  count.guesses++; glow("listen"); travel("wire-1", "blue");
  now("listen", "👂 Listening…  “" + text + "”");
  $("listen-live").textContent = `“${text}”`;
  if (!customerBubble) customerBubble = bubble("customer", "🗣️", "Caller · speaking");
  setText(customerBubble, text, true); drawCounts();
}
export function heardFinal(text, ms) {
  count.finals++; glow("listen"); travel("wire-1", "blue");
  $("listen-live").textContent = "✓ " + text;
  if (!customerBubble) customerBubble = bubble("customer", "🗣️", "Caller");
  customerBubble.querySelector(".who").textContent = "Caller · final sentence";
  setText(customerBubble, text, false); customerBubble = null;
  agentBubble = bubble("agent", "🥪", "Agent · thinking…"); agentBubble.classList.add("typing");
  glow("think"); now("think", "🧠 Thinking about what the caller said…");
  $("think-live").textContent = "thinking…";
  turn = { heard: ms, firstWord: null, firstSound: null, tool: false }; turns.push(turn);
  drawCounts(); drawTimings();
}

// ---------------------------------------------------------------- THINK
export function toolCall(name, args) {
  count.tools++; glow("think"); if (turn) turn.tool = true;
  const text = `${name}(${Object.entries(args).map(([k, v]) => `${k}=${JSON.stringify(v)}`).join(", ")})`;
  now("tool", "🔧 Using a tool: " + text);
  $("think-live").textContent = "🔧 " + name;
  chip(agentBubble, "🔧 " + text, "tool");
  const t = document.querySelector(`.tl[data-name="${name}"]`);       // light up the tool in the tools panel
  if (t) {
    t.classList.add("used", "flash"); setTimeout(() => t.classList.remove("flash"), 900);
    const n = t.querySelector("em"); n.textContent = "×" + ((parseInt(n.textContent.slice(1)) || 0) + 1);
  }
  drawCounts();
}
export function toolResult(result) {
  chip(agentBubble, "↳ " + result, "result");
}
export function replyPiece(text, ms) {
  count.words++; glow("think"); travel("wire-2", "green");
  if (turn && turn.firstWord === null) { turn.firstWord = ms; drawTimings(); }
  if (!agentBubble) agentBubble = bubble("agent", "🥪", "Agent");
  agentBubble.querySelector(".who").textContent = "Agent · replying";
  const t = agentBubble.querySelector(".text");
  t.dataset.raw = (t.dataset.raw || "") + text;
  t.textContent = t.dataset.raw.replace(/<[^>]*>?/g, "");   // hide voice tags like <spell>2</spell>
  now("think", "✍️ Writing the reply…");
  $("think-live").textContent = "✍️ " + t.textContent.slice(-40); scrollChat(); drawCounts();
}
export function replyDone() {
  if (agentBubble) { agentBubble.querySelector(".who").textContent = "Agent"; agentBubble.classList.remove("typing"); }
  agentBubble = null; $("think-live").textContent = "✓ reply complete";
}

// ---------------------------------------------------------------- SPEAK
export function voicePiece(ms, seconds) {
  count.voice++; count.seconds += seconds;
  glow("speak"); glow("speaker"); travel("wire-3", "orange");
  now("speak", "🔊 Speaking the reply…");
  $("speak-live").textContent = "🔊 sending voice to the browser";
  $("meter-out").style.width = "70%"; setTimeout(() => ($("meter-out").style.width = "0"), 120);
  if (turn && turn.firstSound === null) { turn.firstSound = ms; $("first-sound").textContent = `+${ms - turn.heard} ms`; drawTimings(); }
  drawCounts();
}
export function yourTurn() {
  now("", "Your turn: say something");
}

// ---------------------------------------------------------------- the shop: menu, tools, order (from the database)
export function drawMenu(menu) {
  $("menu").innerHTML = "";
  for (const m of menu) {
    const p = document.createElement("p"); p.className = "dish" + (m.in_stock ? "" : " out");
    p.innerHTML = "<span></span><b></b>";
    p.querySelector("span").textContent = m.name + (m.in_stock ? "" : " · sold out");
    p.querySelector("b").textContent = "$" + m.price.toFixed(2);
    $("menu").appendChild(p);
  }
}
export function drawTools(tools) {
  $("tools").innerHTML = "";
  for (const t of tools) {
    const d = document.createElement("div"); d.className = "tl"; d.dataset.name = t.name; d.title = t.about;
    d.innerHTML = "<b></b><span></span><em></em>";
    d.querySelector("b").textContent = t.name; d.querySelector("span").textContent = t.about;
    $("tools").appendChild(d);
  }
}
let lastClosed = null;             // the newest finished order when the page loaded
export function drawOrder(order) {
  const done = order.last_closed;
  if (lastClosed === null) lastClosed = done ? `${done.number}:${done.status}` : "";
  const changed = done && `${done.number}:${done.status}` !== lastClosed;
  const show = changed && !order.lines.length ? done : order;          // keep showing the order we just closed
  $("order-no").textContent = `order #${show.number} · ${show.status}` + (show.customer ? ` · ${show.customer}` : "");
  $("order").innerHTML = show.lines.length ? "" : '<p class="none">empty: the agent adds items with add_to_order</p>';
  for (const l of show.lines) {
    const p = document.createElement("p"); p.className = "item";
    p.innerHTML = '<span class="q"></span><span class="i"></span><b></b>';
    p.querySelector(".q").textContent = l.quantity + "×";
    p.querySelector(".i").textContent = l.item + (l.notes ? ` · ${l.notes}` : "");
    p.querySelector("b").textContent = "$" + (l.quantity * l.price).toFixed(2);
    $("order").appendChild(p);
  }
  const rows = [];
  if (show.discount) rows.push(`<p><span>discount</span><span>−${show.discount}%</span></p>`);
  if (show.pickup) rows.push(`<p><span>pickup</span><span>${escapeHtml(show.pickup)}</span></p>`);
  rows.push(`<p class="total"><span>TOTAL</span><span>$${show.total.toFixed(2)}</span></p>`);
  $("sums").innerHTML = rows.join("");
  $("stamp").hidden = !changed;
  if (changed) {
    const cancelled = done.status === "cancelled";
    $("stamp").className = "stamp" + (cancelled ? " cancel" : "");
    $("stamp").textContent = cancelled ? `✕ ORDER #${done.number} CANCELLED` : `✓ ORDER #${done.number} SENT TO KITCHEN`;
  }
}

// ---------------------------------------------------------------- cost of this call
export function drawCost(c) {
  const usd = (x) => "$" + x.toFixed(4);
  const perMinute = c.seconds > 10 ? `≈ $${(c.total / (c.seconds / 60)).toFixed(3)} per minute` : "";
  $("cost").innerHTML = `
    <div class="cost-total"><b>${usd(c.total)}</b><span>${perMinute}</span></div>
    <div class="cost-row"><span class="c-listen">Listen</span><span class="what">${c.seconds} s of voice · AssemblyAI</span><b>${usd(c.listen)}</b></div>
    <div class="cost-row"><span class="c-think">Think</span><span class="what">${c.tokens_in.toLocaleString()} in · ${c.tokens_out.toLocaleString()} out tokens</span><b>${usd(c.think)}</b></div>
    <div class="cost-row"><span class="c-speak">Speak</span><span class="what">${c.chars.toLocaleString()} characters · Cartesia</span><b>${usd(c.speak)}</b></div>`;
}

// ---------------------------------------------------------------- the event list
const hidden = new Set(["agent_chunk", "tts_chunk"]);          // too many to show by default
export function logRow(msg) {
  if (hidden.has(msg.type) || msg.ms === undefined) return;
  const detail = msg.transcript ?? msg.text ?? msg.result ?? (msg.name ? `${msg.name}(${JSON.stringify(msg.args)})` : "");
  const row = document.createElement("div"); row.className = "row";
  row.innerHTML = `<span class="t">+${(msg.ms / 1000).toFixed(2)}s</span><span class="y ${msg.type}">${msg.type}</span><span class="d"></span>`;
  row.querySelector(".d").textContent = detail;
  const box = $("log"); const atEnd = box.scrollHeight - box.scrollTop - box.clientHeight < 40;
  box.appendChild(row); if (atEnd) box.scrollTop = box.scrollHeight;
}
document.querySelectorAll("[data-filter]").forEach((b) => (b.onclick = () => {
  const t = b.dataset.filter; hidden.has(t) ? hidden.delete(t) : hidden.add(t); b.classList.toggle("on");
}));

// ---------------------------------------------------------------- small helpers
function status(kind, text) { $("status").className = "pill " + kind; $("status").lastChild.textContent = text; }
function setButtons(inCall) { $("demo").disabled = $("talk").disabled = inCall; $("hangup").disabled = !inCall; }
function drawCounts() {
  $("n-pieces").textContent = count.pieces;
  $("n-guesses").textContent = count.guesses; $("n-finals").textContent = count.finals;
  $("n-tools").textContent = count.tools; $("n-words").textContent = count.words;
  $("n-voice").textContent = count.voice; $("n-seconds").textContent = count.seconds.toFixed(1);
}
function drawTimings() {
  $("timings").innerHTML = turns.length ? "" : '<p class="none">after the caller\'s first sentence</p>';
  turns.slice(-4).forEach((t, i) => {
    const word = t.firstWord === null ? null : t.firstWord - t.heard, sound = t.firstSound === null ? null : t.firstSound - t.heard;
    const pct = (x) => Math.min(100, (x / 3000) * 100);
    const div = document.createElement("div"); div.className = "turn";
    div.innerHTML = `<div class="label"><span>Sentence ${turns.length - Math.min(4, turns.length) + i + 1}${t.tool ? " · used a tool" : ""}</span><b>${sound === null ? "…" : "+" + sound + " ms"}</b></div>
      <div class="bar"><i class="w" style="width:${word === null ? 0 : pct(word)}%"></i><i class="s" style="width:${sound === null || word === null ? 0 : pct(sound - word)}%"></i></div>`;
    $("timings").appendChild(div);
  });
}
const timers = {};
function glow(node) {
  const el = $("node-" + node); el.classList.add("hot");
  clearTimeout(timers[node]); timers[node] = setTimeout(() => el.classList.remove("hot"), 900);
}
const lastDot = {};
function travel(wire, color) {
  if (performance.now() - (lastDot[wire] || 0) < 80) return; lastDot[wire] = performance.now();
  const d = document.createElement("i"); d.className = "dot " + color; $(wire).appendChild(d); setTimeout(() => d.remove(), 600);
}
function bubble(kind, icon, who) {
  const m = document.createElement("div"); m.className = "msg " + kind;
  m.innerHTML = `<div class="avatar">${icon}</div><div class="body"><div class="who">${who}</div><div class="chips"></div><div class="text"></div></div>`;
  add(m); return m;
}
function setText(b, text, partial) { const t = b.querySelector(".text"); t.textContent = text; t.classList.toggle("partial", partial); scrollChat(); }
function chip(b, text, kind) { if (!b) return; const c = document.createElement("span"); c.className = "chip " + kind; c.textContent = text; b.querySelector(".chips").appendChild(c); scrollChat(); }
function add(el) { $("chat").appendChild(el); scrollChat(); }
function scrollChat() { $("chat").scrollTop = $("chat").scrollHeight; }
function loudness(numbers) { let m = 0; for (const n of numbers) m = Math.max(m, Math.abs(n)); return Math.min(1, (m / 32768) * 1.6); }
function escapeHtml(s) { return String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]); }
