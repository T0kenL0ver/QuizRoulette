"""Drei kleine Browser-Bausteine mit etwas JavaScript.

Python allein kann im Browser keine Tasten abfangen. Darum steckt hier ein
kleines Stück JavaScript (Ausnahme von der Regel "nur Python"):
- tasten(): echte Tastatur am Computer. A bis Z rät, Enter geht weiter.
- podium(): das Siegerpodest. Leertaste oder Antippen lässt die Figur springen.
- musik(): Chiptune-Musik, direkt im Browser erzeugt.
"""

import streamlit as st

KEYS_JS = """
const listeners = new WeakMap()

export default function (component) {
  const { parentElement, setTriggerValue } = component
  const old = listeners.get(parentElement)
  if (old) window.removeEventListener("keydown", old, true)

  const onKey = (event) => {
    if (event.ctrlKey || event.metaKey || event.altKey || event.repeat) return
    const path = event.composedPath ? event.composedPath() : [event.target]
    if (path.some((el) => el && (el.tagName === "INPUT" || el.tagName === "TEXTAREA"))) return
    const key = (event.key || "").toUpperCase()
    const letter = /^[A-Z]$/.test(key)
    if (!letter && event.key !== "Enter") return
    // Streamlit hat eigene Tasten (C = Cache leeren, R = neu laden): die fangen wir vorher ab
    event.preventDefault()
    event.stopImmediatePropagation()
    setTriggerValue("pressed", letter ? key : "ENTER")
  }
  window.addEventListener("keydown", onKey, true)
  listeners.set(parentElement, onKey)
  return () => {
    window.removeEventListener("keydown", onKey, true)
    listeners.delete(parentElement)
  }
}
"""

PODIUM_CSS = """
.scene { position:relative; height:350px; overflow:hidden; user-select:none; cursor:pointer;
         font-family:"VT323", monospace; color:#fff; touch-action:manipulation; }
.title { text-align:center; font-weight:bold; font-size:22px; color:#ffd93b; text-shadow:3px 3px 0 #000;
         padding-top:6px; }
.stage { position:absolute; left:0; right:0; bottom:28px; display:flex; justify-content:center;
         align-items:flex-end; gap:6px; }
.column { width:96px; display:flex; flex-direction:column; align-items:center; }
.name { font-weight:bold; font-size:13px; margin:4px 0; max-width:96px; overflow:hidden;
        white-space:nowrap; text-shadow:2px 2px 0 #000; }
.block { width:96px; display:flex; justify-content:center; padding-top:6px; font-size:30px;
         font-weight:bold; color:#000; box-shadow:inset -6px -6px 0 rgba(0,0,0,.25); }
.fig { display:grid; grid-template-columns:repeat(12, 5px); grid-auto-rows:5px; }
.fig.idle { animation: bob 1.2s steps(2) infinite; }
.fig.jump { animation: jump .55s cubic-bezier(.3,.7,.4,1); }
.fig.hop { animation: hop .45s ease-out; }
.hint { position:absolute; left:0; right:0; bottom:4px; text-align:center; font-size:12px; opacity:.85; }
.bit { position:absolute; top:-12px; width:7px; height:7px; animation: fall linear infinite; }
@keyframes bob { 50% { transform: translateY(-3px); } }
@keyframes jump {
  0% { transform: scale(1.15, .85); }
  15% { transform: translateY(-20px) scale(.9, 1.1); }
  50% { transform: translateY(-90px); }
  85% { transform: translateY(0) scale(1.15, .85); }
  100% { transform: none; }
}
@keyframes hop { 50% { transform: translateY(-24px); } }
@keyframes fall { to { transform: translateY(360px) rotate(360deg); } }
@media (prefers-reduced-motion: reduce) {
  .fig.idle, .bit { animation: none; }
}
"""

PODIUM_JS = """
const CROWN = ["..y..yy..y..", "..yyyyyyyy.."]
const PLACES = { 1: ["#f1c40f", 120], 2: ["#bdc3c7", 80], 3: ["#cd7f32", 50] }
const state = new WeakMap()

function figure(player, crown) {
  const rows = (crown ? CROWN : ["............", "............"]).concat(player.rows)
  const el = document.createElement("div")
  el.className = "fig idle"
  for (const row of rows) for (const ch of row) {
    const px = document.createElement("div")
    if (player.colors[ch]) px.style.background = player.colors[ch]
    el.appendChild(px)
  }
  return el
}

export default function (component) {
  const { data, parentElement } = component
  const old = state.get(parentElement)
  if (old) old()

  const scene = document.createElement("div")
  scene.className = "scene"
  scene.setAttribute("role", "img")
  scene.setAttribute("aria-label", data.title || "Siegerpodest")

  if (data.confetti) {
    const colors = ["#e74c3c", "#f1c40f", "#2ecc71", "#3d9be8", "#ffffff", "#9b59b6"]
    for (let i = 0; i < 40; i++) {
      const bit = document.createElement("div")
      bit.className = "bit"
      bit.style.left = Math.random() * 100 + "%"
      bit.style.background = colors[i % colors.length]
      bit.style.animationDuration = 2 + Math.random() * 3 + "s"
      bit.style.animationDelay = -Math.random() * 5 + "s"
      scene.appendChild(bit)
    }
  }

  const title = document.createElement("div")
  title.className = "title"
  title.textContent = data.title || ""
  scene.appendChild(title)

  const stage = document.createElement("div")
  stage.className = "stage"
  let mine = null
  for (const place of [2, 1, 3]) {
    const player = (data.players || []).find((p) => p.place === place)
    const column = document.createElement("div")
    column.className = "column"
    if (player) {
      const fig = figure(player, place === 1)
      column.appendChild(fig)
      const name = document.createElement("div")
      name.className = "name"
      name.textContent = player.name
      column.appendChild(name)
      if (player.me) mine = { fig, high: place === 1 }
    }
    const block = document.createElement("div")
    block.className = "block"
    block.style.background = PLACES[place][0]
    block.style.height = PLACES[place][1] + "px"
    block.textContent = place
    column.appendChild(block)
    stage.appendChild(column)
  }
  scene.appendChild(stage)

  const hint = document.createElement("div")
  hint.className = "hint"
  let jumps = 0
  const showHint = () => {
    hint.textContent = mine ? "Leertaste oder Antippen = Springen  ·  Sprünge: " + jumps : ""
  }
  showHint()
  scene.appendChild(hint)
  // Nur unseren Kasten leeren: daneben liegt das CSS, das muss bleiben
  let root = parentElement.querySelector(".podium-root")
  if (!root) {
    root = document.createElement("div")
    root.className = "podium-root"
    parentElement.appendChild(root)
  }
  root.replaceChildren(scene)

  const jump = () => {
    if (!mine) return
    const cls = mine.high ? "jump" : "hop"
    mine.fig.classList.remove("idle", "jump", "hop")
    void mine.fig.offsetWidth  // Animation neu starten
    mine.fig.classList.add(cls)
    jumps += 1
    showHint()
  }
  mine && mine.fig.addEventListener("animationend", () => {
    mine.fig.classList.remove("jump", "hop")
    mine.fig.classList.add("idle")
  })
  const onKey = (event) => {
    const path = event.composedPath ? event.composedPath() : [event.target]
    if (path.some((el) => el && (el.tagName === "INPUT" || el.tagName === "TEXTAREA" || el.tagName === "BUTTON"))) return
    if (event.code === "Space") {
      event.preventDefault()
      jump()
    }
  }
  scene.onpointerdown = jump
  window.addEventListener("keydown", onKey)
  const cleanup = () => window.removeEventListener("keydown", onKey)
  state.set(parentElement, cleanup)
  return cleanup
}
"""

MUSIC_CSS = """
.musik { background:#12083a; color:#fff; border:3px solid #fff; box-shadow:0 4px 0 #000; padding:4px 12px;
         font-family:"VT323", monospace; font-size:14px; cursor:pointer; }
"""

# Eigene kleine Chiptune-Melodien, im Browser erzeugt (keine Musikdateien).
# Zahlen sind Halbtöne über dem Grundton A, null ist eine Pause.
MUSIC_JS = """
const TRACKS = {
  menu:  { step: 0.21, lead: [12,null,16,19,null,16,14,null, 10,null,14,17,null,14,12,null,
                              8,null,12,15,null,19,17,15, 14,null,10,null,14,17,19,null],
           bass: [0,-2,-4,-2] },
  spiel: { step: 0.15, lead: [12,15,19,15,12,15,20,19, 10,14,17,14,10,14,19,17,
                              8,12,15,12,8,12,17,15, 7,11,14,17,19,17,14,11],
           bass: [0,-2,-4,-5] },
  sieg:  { step: 0.14, lead: [12,12,12,16,19,null,16,19, 24,null,19,null,24,null,null,null,
                              17,17,17,21,24,null,21,24, 26,24,23,21,19,null,null,null],
           bass: [3,3,8,10] },
}

function player() {
  if (window.herzMusik) return window.herzMusik
  const m = { ctx: null, mode: "menu", step: 0, next: 0, on: localStorage.getItem("herzMusik") !== "aus" }

  const tone = (semitone, when, length, type, volume) => {
    const osc = m.ctx.createOscillator()
    const gain = m.ctx.createGain()
    osc.type = type
    osc.frequency.value = 220 * Math.pow(2, semitone / 12)
    gain.gain.setValueAtTime(volume, when)
    gain.gain.exponentialRampToValueAtTime(0.001, when + length)
    osc.connect(gain).connect(m.ctx.destination)
    osc.start(when)
    osc.stop(when + length)
  }

  // Plant die nächsten Töne immer ein Stück im Voraus
  setInterval(() => {
    if (!m.ctx || !m.on || m.ctx.state !== "running") return
    const track = TRACKS[m.mode]
    if (m.next < m.ctx.currentTime) m.next = m.ctx.currentTime + 0.05
    while (m.next < m.ctx.currentTime + 0.4) {
      const i = m.step % track.lead.length
      const note = track.lead[i]
      if (note !== null) tone(note, m.next, track.step * 1.4, "square", 0.025)
      const root = track.bass[Math.floor(i / 8)]
      if (i % 2 === 0) tone(root - 12 + (i % 4 === 2 ? 12 : 0), m.next, track.step * 1.6, "triangle", 0.09)
      m.step += 1
      m.next += track.step
    }
  }, 100)

  // Browser erlauben Ton erst nach einem Klick oder Tastendruck
  m.wake = () => {
    if (!m.on) return
    if (!m.ctx) m.ctx = new (window.AudioContext || window.webkitAudioContext)()
    if (m.ctx.state === "suspended") m.ctx.resume()
  }
  window.addEventListener("pointerdown", m.wake, true)
  window.addEventListener("keydown", m.wake, true)
  window.herzMusik = m
  return m
}

export default function (component) {
  const { data, parentElement } = component
  const m = player()
  if (m.mode !== data.mode) {
    m.mode = data.mode
    m.step = 0
  }
  const button = parentElement.querySelector(".musik")
  const label = () => { button.textContent = m.on ? "MUSIK: AN" : "MUSIK: AUS" }
  button.onpointerdown = (event) => event.stopPropagation()
  button.onclick = () => {
    // Beim allerersten Klick läuft noch kein Ton: dann starten statt ausschalten
    if (m.on && !m.ctx) m.wake()
    else {
      m.on = !m.on
      localStorage.setItem("herzMusik", m.on ? "an" : "aus")
      if (m.on) m.wake()
      else if (m.ctx) m.ctx.suspend()
    }
    label()
  }
  label()
}
"""

_MUSIK = st.components.v2.component(
    "herzschlag_musik", html='<button class="musik" type="button"></button>\n', css=MUSIC_CSS, js=MUSIC_JS)
_TASTEN = st.components.v2.component("herzschlag_tasten", html="<span></span>\n", js=KEYS_JS)
_PODIUM = st.components.v2.component("herzschlag_podium", html='<div class="podium-root"></div>\n', css=PODIUM_CSS, js=PODIUM_JS)


def tasten(on_press):
    """Hört auf die echte Tastatur. Der gedrückte Buchstabe steht danach in pressed_key()."""
    _TASTEN(key="tasten", on_pressed_change=on_press)


def pressed_key():
    """Welche Taste gerade gedrückt wurde (im Callback von tasten() aufrufen)."""
    value = st.session_state.get("tasten")
    if value is None:
        return None
    if isinstance(value, dict):
        return value.get("pressed")
    return getattr(value, "pressed", None)


def podium(title, players, confetti):
    """players: [{"name", "place" (1-3), "rows", "colors" (die Figur), "me" (True/False)}]."""
    _PODIUM(key="podium", data={"title": title, "players": players, "confetti": confetti})


def musik(mode):
    """Hintergrundmusik mit An/Aus-Knopf. mode: "menu", "spiel" oder "sieg"."""
    _MUSIK(key="musik", data={"mode": mode})


COPY_CSS = """
.box { display:flex; flex-wrap:wrap; gap:10px; align-items:center; justify-content:center; padding-bottom:6px;
       font-family:"VT323", monospace; color:#fff; }
.code { font-size:34px; letter-spacing:6px; color:#ffd93b; border:3px dashed #fff; padding:0 6px 0 12px;
        user-select:all; }
button { font-family:inherit; font-size:20px; color:#fff; background:#d92b52; border:3px solid #fff;
         box-shadow:0 4px 0 #000; padding:6px 14px; cursor:pointer; }
button:active { transform:translateY(3px); box-shadow:0 1px 0 #000; }
"""

COPY_JS = """
export default function (component) {
  const { data, parentElement } = component
  parentElement.querySelector(".code").textContent = data.code
  for (const button of parentElement.querySelectorAll("button")) {
    const value = button.dataset.what === "code" ? data.code : data.link
    const label = button.dataset.what === "code" ? "Code kopieren" : "Link kopieren"
    button.textContent = label
    button.onclick = async () => {
      try {
        await navigator.clipboard.writeText(value)
        button.textContent = "Kopiert!"
        setTimeout(() => { button.textContent = label }, 1500)
      } catch (error) {
        window.prompt("Zum Kopieren markieren:", value)
      }
    }
  }
}
"""

_COPY = st.components.v2.component(
    "pippop_kopieren", css=COPY_CSS, js=COPY_JS,
    html='<div class="box"><span class="code"></span><button type="button" data-what="code"></button>'
         '<button type="button" data-what="link"></button></div>\n')


def kopieren(code, link):
    """Der Welt-Code groß, mit Knöpfen zum Kopieren von Code und Einladungs-Link."""
    _COPY(key="kopieren", data={"code": code, "link": link})


# --- Spielstand im Browser speichern (localStorage) ---
# Der Online-Server vergisst alles bei jedem Neustart. Der Browser merkt sich den Spielstand.
SAVE_JS = """
export default function (component) {
  const { data, setTriggerValue } = component
  try {
    if (data.want) setTriggerValue("loaded", localStorage.getItem("pippop") || "{}")
    else if (data.save) localStorage.setItem("pippop", data.save)
  } catch (error) {
    if (data.want) setTriggerValue("loaded", "{}")  // privater Modus: dann eben ohne Speichern
  }
}
"""

_SPEICHER = st.components.v2.component("pippop_speicher", html="<span></span>\n", js=SAVE_JS)


def speicher(want, save, on_loaded):
    """want=True: gespeicherten Spielstand holen (kommt in loaded()). Sonst: save (Text) speichern."""
    st.html("<style>.st-key-speicher_box{display:none}</style>")
    with st.container(key="speicher_box"):
        _SPEICHER(key="speicher", data={"want": want, "save": save}, on_loaded_change=on_loaded)


def loaded():
    """Der gespeicherte Spielstand als Text (im Callback von speicher() aufrufen)."""
    value = st.session_state.get("speicher")
    if isinstance(value, dict):
        return value.get("loaded")
    return getattr(value, "loaded", None)
