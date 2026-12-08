"""Zwei kleine Browser-Bausteine mit etwas JavaScript.

Python allein kann im Browser keine Tasten abfangen. Darum steckt hier ein
kleines Stück JavaScript (Ausnahme von der Regel "nur Python"):
- tasten(): echte Tastatur am Computer. A bis Z rät, Enter geht weiter.
- podium(): das Siegerpodest. Leertaste oder Antippen lässt die Figur springen.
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
.scene { position:relative; height:330px; overflow:hidden; user-select:none; cursor:pointer;
         font-family:monospace; color:#fff; touch-action:manipulation; }
.title { text-align:center; font-weight:bold; font-size:22px; color:#ffd93b; text-shadow:3px 3px 0 #000;
         padding-top:6px; }
.stage { position:absolute; left:0; right:0; bottom:28px; display:flex; justify-content:center;
         align-items:flex-end; gap:6px; }
.column { width:96px; display:flex; flex-direction:column; align-items:center; }
.name { font-weight:bold; font-size:13px; margin:4px 0; max-width:96px; overflow:hidden;
        white-space:nowrap; text-shadow:2px 2px 0 #000; }
.block { width:96px; display:flex; justify-content:center; padding-top:6px; font-size:30px;
         font-weight:bold; color:#000; box-shadow:inset -6px -6px 0 rgba(0,0,0,.25); }
.fig { display:grid; grid-template-columns:repeat(8, 7px); grid-auto-rows:7px; }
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
const FIGURE = ["..hhhh..", ".hssssh.", ".skssks.", ".ssssss.", "..ssss..", ".tttttt.",
                "tttttttt", "t.tttt.t", "..tttt..", "..p..p..", "..p..p.."]
const CROWN = ["y..yy..y", "yyyyyyyy"]
const PLACES = { 1: ["#f1c40f", 120], 2: ["#bdc3c7", 80], 3: ["#cd7f32", 50] }
const state = new WeakMap()

function figure(shirt, crown) {
  const colors = { h: "#6e4b2a", s: "#f2c49b", k: "#222", t: shirt, p: "#334", y: "#ffd93b" }
  const rows = (crown ? CROWN : ["........", "........"]).concat(FIGURE)
  const el = document.createElement("div")
  el.className = "fig idle"
  for (const row of rows) for (const ch of row) {
    const px = document.createElement("div")
    if (colors[ch]) px.style.background = colors[ch]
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
      const fig = figure(player.shirt, place === 1)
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
    """players: [{"name", "place" (1-3), "shirt" (Farbe), "me" (True/False)}]."""
    _PODIUM(key="podium", data={"title": title, "players": players, "confetti": confetti})
