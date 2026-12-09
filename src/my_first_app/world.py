"""Die begehbare Pippop-Welt.

Bewegung braucht 60 Bilder pro Sekunde direkt im Browser, darum ist dieses Spielfeld
in JavaScript gezeichnet (Canvas). Python sagt nur, wie die Figuren aussehen, und
erfährt, welches Gebäude betreten wird.
"""

import functools

import streamlit as st

from my_first_app import avatar

# Die Karten. Neue Orte kann man hier einfach eintragen.
# stations: (Kennung, x, Breite, Name)   crates: Kisten [x, y]   stars: Sterne [x, y]
# left / right: welche Karte am linken / rechten Rand anschließt
MAPS = {
    "altstadt": {
        "name": "ALTSTADT", "width": 1080, "theme": "abend", "left": None, "right": "hafen",
        "stations": [("quiz", 190, 92, "QUIZNIGHT"), ("boutique", 330, 62, "BOUTIQUE"),
                     ("missions", 600, 60, "MISSIONEN"), ("records", 820, 54, "REKORDE")],
        "crates": [[250, 128], [272, 108], [440, 124], [700, 122], [725, 102], [930, 120]],
        "stars": [[135, 128], [260, 108], [282, 86], [400, 104], [470, 98], [540, 126], [712, 100], [737, 78],
                  [940, 96], [1040, 124]],
    },
    "hafen": {
        "name": "HAFEN", "width": 1200, "theme": "hafen", "left": "altstadt", "right": "park",
        "stations": [("jump", 230, 84, "JUMP WORLD"), ("prison", 760, 110, "FÄHRE ZUM KNAST")],
        "crates": [[120, 128], [380, 128], [400, 108], [420, 88], [600, 120], [960, 128], [980, 108], [1080, 120]],
        "stars": [[60, 126], [130, 104], [430, 64], [520, 126], [610, 96], [700, 126], [990, 84], [1090, 96],
                  [1150, 126], [340, 126]],
    },
    "park": {
        "name": "STERNENPARK", "width": 1000, "theme": "nacht", "left": "hafen", "right": None,
        "stations": [("trophies", 520, 84, "STERNWARTE")],
        "crates": [[140, 124], [180, 104], [220, 84], [380, 120], [700, 124], [740, 104], [880, 120]],
        "stars": [[60, 126], [150, 100], [190, 80], [230, 60], [300, 126], [390, 96], [640, 126], [750, 80],
                  [890, 96], [960, 126]],
    },
}

# Bewohner: (Name, Figur, Karte, Position, Laufweite, Sätze)
NEIGHBOURS = [
    ("Mimi", "1,4,4,1,0,3,0", "altstadt", 105, 25,
     ["Willkommen in Pippop!", "Lauf zur Quiznight und drück E.", "Rechts geht es zum Hafen."]),
    ("Bruno", "0,1,0,0,2,0,1", "altstadt", 520, 40,
     ["Am Missionsbrett gibt es jeden Tag neue Aufgaben.", "Alle drei geschafft = Bonus-Pips!"]),
    ("Kapitänin Kim", "4,3,7,1,0,4,2", "hafen", 560, 30,
     ["Die Fähre bringt dich zum Knast-Turm.", "Aus dem Turm ist noch keiner raus ... oder?"]),
    ("Kommissar Knut", "0,0,0,0,3,1,0", "hafen", 990, 30,
     ["Ich habe den Kronen-Dieb geschnappt!", "Oder ... doch nicht?"]),
    ("Nova", "5,5,0,0,5,0,2", "park", 300, 35,
     ["Siehst du die Sterne? Spring!", "Alle Sterne eines Ortes = Feuerwerk!"]),
    ("Professor Pi", "6,2,5,5,1,1,1", "park", 760, 30,
     ["In der Sternwarte hängen deine Trophäen.", "Jeder Erfolg gibt Pips."]),
]


def star_total(map_id):
    return len(MAPS[map_id]["stars"])


CSS = """
.world { position:relative; user-select:none; -webkit-user-select:none; font-family:"VT323", monospace; color:#fff; }
canvas { display:block; width:100%; height:min(62vh, 470px); min-height:300px; image-rendering:pixelated;
         border:4px solid #fff; box-shadow:0 0 0 4px #ff3d81, 0 0 0 8px #000; box-sizing:border-box; }
button { font-family:inherit; font-size:22px; color:#fff; background:#2a1660; border:3px solid #fff;
         box-shadow:0 5px 0 #000; padding:8px 16px; cursor:pointer; touch-action:none; }
button:active { transform:translateY(4px); box-shadow:0 1px 0 #000; }
.pad { display:flex; justify-content:space-between; gap:8px; margin-top:16px; }
.pad div { display:flex; gap:8px; }
.pad button { min-width:62px; min-height:54px; }
.help { text-align:center; font-size:18px; opacity:.85; margin-top:8px; }
.pause { position:absolute; inset:0; background:rgba(8,4,28,.88); display:none; flex-direction:column;
         align-items:center; justify-content:center; gap:16px; }
.pause.open { display:flex; }
@media (max-width: 500px) {
  .pad, .pad div { gap:5px; }
  .pad button { min-width:48px; padding:6px 8px; }
}
.pause button { min-width:220px; }
"""

HTML = """
<div class="world">
  <canvas aria-label="Pippop-Welt"></canvas>
  <div class="pause">
    <div style="font-size:34px;color:#ffd93b">PAUSE</div>
    <button data-do="resume">Weiter</button>
    <button data-do="settings">Einstellungen</button>
    <button data-do="boutique">Figur ändern</button>
    <button data-do="music">Musik an / aus</button>
  </div>
  <div class="pad">
    <div><button data-hold="left">&lt;</button><button data-hold="right">&gt;</button></div>
    <div><button data-do="pause">II</button><button data-do="use">E</button><button data-hold="jump">SPRUNG</button></div>
  </div>
  <div class="help">A / D laufen · Leertaste springen · E eintreten · ESC Pause · am Rand geht es weiter</div>
</div>
"""

JS = """
const H = 180, GROUND = 152
const running = new WeakMap()
// Bleibt erhalten, wenn man ein Gebäude betritt und zurückkommt
const memory = window.pippop || (window.pippop = {})
memory.hero = memory.hero || { x: 60, y: GROUND, vx: 0, vy: 0, ground: true, face: 1 }
memory.map = memory.map || "altstadt"
memory.held = memory.held || { left: false, right: false, jump: false }
memory.friends = memory.friends || {}
memory.time = memory.time || 0
memory.fx = memory.fx || []
if (!memory.stars || Array.isArray(memory.stars)) memory.stars = {}

function sprite(rows, colors) {
  const c = document.createElement("canvas")
  c.width = rows[0].length
  c.height = rows.length
  const g = c.getContext("2d")
  rows.forEach((row, y) => [...row].forEach((ch, x) => {
    if (colors[ch]) { g.fillStyle = colors[ch]; g.fillRect(x, y, 1, 1) }
  }))
  return c
}

export default function (component) {
  // Wird bei jeder Neuigkeit (jede Sekunde) neu aufgerufen: alles Bleibende steht in memory
  const { data, parentElement, setTriggerValue, setStateValue } = component
  if (running.has(parentElement)) running.get(parentElement)()

  const root = parentElement.querySelector(".world")
  const canvas = root.querySelector("canvas")
  const pause = root.querySelector(".pause")
  const ctx = canvas.getContext("2d")
  const hero = data.frames.map((rows) => sprite(rows, data.colors))
  const people = data.neighbours.map((n) => ({ ...n, images: n.frames.map((rows) => sprite(rows, n.colors)) }))
  const friends = data.friends.map((f) => ({ ...f, images: f.frames.map((rows) => sprite(rows, f.colors)) }))
  for (const [id, list] of Object.entries(data.stars)) {
    memory.stars[id] = [...new Set([...(memory.stars[id] || []), ...list])]
  }
  if (!data.maps[memory.map]) memory.map = "altstadt"
  const held = memory.held
  const p = memory.hero
  let paused = !!memory.paused, near = null, frame = 0, time = memory.time, last = 0, W = 320
  pause.classList.toggle("open", paused)
  const map = () => data.maps[memory.map]
  const got = () => memory.stars[memory.map] || (memory.stars[memory.map] = [])

  const rect = (x, y, w, h, color) => { ctx.fillStyle = color; ctx.fillRect(Math.round(x), Math.round(y), w, h) }
  const text = (value, x, y, size, color, align) => {
    ctx.font = size + 'px "VT323", monospace'
    ctx.textAlign = align || "center"
    ctx.fillStyle = "#000"
    ctx.fillText(value, Math.round(x) + 1, Math.round(y) + 1)
    ctx.fillStyle = color
    ctx.fillText(value, Math.round(x), Math.round(y))
  }

  const act = (what) => {
    if (what === "pause" || what === "resume") {
      paused = what === "pause" ? !paused : false
      memory.paused = paused
      pause.classList.toggle("open", paused)
    } else if (what === "use") {
      if (near && !paused) { release(); setTriggerValue("enter", near.id) }
    } else if (what === "music") {
      const m = window.herzMusik
      if (!m) return
      m.on = !m.on
      localStorage.setItem("herzMusik", m.on ? "an" : "aus")
      if (m.on) m.wake()
      else if (m.ctx) m.ctx.suspend()
    } else {
      memory.paused = false
      release()
      setTriggerValue("enter", what)
    }
  }

  // --- Steuerung ---
  const KEYS = { KeyA: "left", ArrowLeft: "left", KeyD: "right", ArrowRight: "right", Space: "jump", KeyW: "jump",
                 ArrowUp: "jump" }
  const onKey = (event) => {
    if (event.ctrlKey || event.metaKey || event.altKey) return
    const path = event.composedPath()
    if (path.some((el) => el.tagName === "INPUT" || el.tagName === "TEXTAREA")) return
    const down = event.type === "keydown"
    const key = KEYS[event.code]
    if (key) held[key] = down
    else if ((event.code === "KeyE" || event.code === "Enter") && down && !event.repeat) act("use")
    else if (event.code === "Escape" && down) act("pause")
    else if (event.code !== "KeyC" && event.code !== "KeyR") return  // C und R gehören sonst Streamlit
    event.preventDefault()
    event.stopImmediatePropagation()
  }
  window.addEventListener("keydown", onKey, true)
  window.addEventListener("keyup", onKey, true)
  function release() { held.left = held.right = held.jump = false }
  window.addEventListener("blur", release)
  root.querySelectorAll("[data-hold]").forEach((button) => {
    const key = button.dataset.hold
    button.onpointerdown = (e) => { e.preventDefault(); held[key] = true }
    button.onpointerup = button.onpointerleave = button.onpointercancel = () => { held[key] = false }
  })
  root.querySelectorAll("[data-do]").forEach((button) => { button.onclick = () => act(button.dataset.do) })

  // Eigene Position an die anderen schicken (höchstens alle 400 ms und nur bei Änderung)
  const share = () => {
    if (!friends.length) return
    const now = Date.now()
    const where = [Math.round(p.x), Math.round(p.y), p.face, memory.map]
    if (now - (memory.sentAt || 0) > 400 && String(where) !== memory.sent) {
      memory.sentAt = now
      memory.sent = String(where)
      setStateValue("pos", where)
    }
  }

  // --- Feuerwerk, wenn alle Sterne eines Ortes gesammelt sind ---
  const COLORS = ["#ffd93b", "#5ff2ff", "#ff5dd0", "#7be08a", "#ff8a4c", "#ffffff"]
  const fireworks = (dt) => {
    const show = memory.show
    if (show && show.map === memory.map && time < show.until && Math.random() < dt * 3.5) {
      const cam = camera()
      memory.fx.push({ x: cam + 20 + Math.random() * (W - 40), y: GROUND, vx: 0, vy: -150 - Math.random() * 40,
                       rocket: true, life: 0.9 + Math.random() * 0.4, color: COLORS[Math.floor(Math.random() * 6)] })
    }
    for (const f of memory.fx) {
      f.life -= dt
      f.vy += (f.rocket ? 60 : 50) * dt
      f.x += f.vx * dt
      f.y += f.vy * dt
      if (f.rocket && f.life <= 0) {
        for (let i = 0; i < 28; i++) {
          const a = i / 28 * Math.PI * 2, speed = 40 + (i % 3) * 18
          memory.fx.push({ x: f.x, y: f.y, vx: Math.cos(a) * speed, vy: Math.sin(a) * speed, life: 1.1,
                           color: i % 4 ? f.color : "#fff" })
        }
      }
    }
    memory.fx = memory.fx.filter((f) => f.life > 0)
  }

  // --- Bewegung ---
  const camera = () => Math.round(Math.max(0, Math.min(map().width - W, p.x - W / 2)))
  const update = (dt) => {
    time += dt
    memory.time = time
    const m = map()
    p.vx = ((held.right ? 1 : 0) - (held.left ? 1 : 0)) * 95
    if (p.vx) p.face = Math.sign(p.vx)
    if (held.jump && p.ground) { p.vy = -215; p.ground = false }
    p.vy += 620 * dt
    const before = p.y
    p.x += p.vx * dt
    // Am Rand geht es zur nächsten Karte
    if (p.x < 6 && m.left) { memory.map = m.left; p.x = data.maps[m.left].width - 24; memory.friends = {}; return }
    if (p.x > m.width - 6 && m.right) { memory.map = m.right; p.x = 24; memory.friends = {}; return }
    p.x = Math.max(8, Math.min(m.width - 8, p.x))
    p.y += p.vy * dt
    p.ground = false
    if (p.y >= GROUND) { p.y = GROUND; p.vy = 0; p.ground = true }
    for (const [x, y] of m.crates) {
      // Nur von oben landet man auf einer Kiste
      if (p.vy >= 0 && before <= y && p.y >= y && p.x > x - 6 && p.x < x + 26) { p.y = y; p.vy = 0; p.ground = true }
    }
    const mine = got()
    m.stars.forEach(([x, y], i) => {
      if (mine.includes(i) || Math.abs(p.x - x) >= 9 || Math.abs(p.y - 9 - y) >= 14) return
      mine.push(i)
      memory.fx.push(...[0, 1, 2, 3, 4, 5].map((k) => ({ x, y, vx: Math.cos(k) * 40, vy: Math.sin(k) * 40 - 20,
                                                        life: 0.5, color: "#ffd93b" })))
      if (mine.length === m.stars.length) memory.show = { map: memory.map, until: time + 8 }
      setTriggerValue("star", memory.map + ":" + i)
    })
    near = m.stations.find((s) => p.x > s.x - 6 && p.x < s.x + s.w + 6) || null
    frame = !p.ground ? 1 : p.vx ? [1, 0, 2, 0][Math.floor(time * 9) % 4] : 0
  }

  // --- Hintergründe ---
  const city = (cam, colors) => {
    for (const [speed, color, base] of colors) {
      for (let i = 0; i < 50; i++) {
        const x = i * 34 - cam * speed
        if (x < -34 || x > W) continue
        const h = base + (i * 37) % 34
        rect(x, GROUND - h, 30, h, color)
        for (let y = 6; y < h - 6; y += 9) rect(x + 5 + (i * y) % 18, GROUND - h + y, 3, 3, "#ffb347")
      }
    }
  }
  const twinkle = (count, height) => {
    for (let i = 0; i < count; i++) {
      if ((time * 2 + i) % 5 > 0.6) rect(((i * 67) % (W + 40)), (i * 23) % height, 1, 1, "#fff")
    }
  }
  const backgrounds = {
    abend: (cam) => {
      const sky = ["#1a0f4a", "#2d1664", "#4e1f75", "#7d2a7c", "#b53d73", "#e45d5e", "#ff8a4c", "#ffb85a"]
      sky.forEach((color, i) => rect(0, i * 20, W, 20, color))
      twinkle(50, 60)
      const wx = 420 - cam * 0.3, wy = 80
      rect(wx - 14, wy, 3, 62, "#3b1d5c"); rect(wx + 11, wy, 3, 62, "#3b1d5c")
      for (let i = 0; i < 12; i++) {
        const a = time * 0.25 + i * Math.PI / 6
        for (let r = 6; r < 40; r += 5) rect(wx + Math.cos(a) * r, wy + Math.sin(a) * r, 1, 1, "#6b3a8a")
        rect(wx + Math.cos(a) * 42 - 2, wy + Math.sin(a) * 42 - 2, 5, 5, ["#ff5dd0", "#ffd93b", "#5ff2ff"][i % 3])
      }
      city(cam, [[0.25, "#4a2166", 40], [0.55, "#2b1348", 22]])
      for (let i = 0; i < 4; i++) {
        const x = ((i * 130 + time * (4 + i)) % (W + 60)) - 40
        rect(x, 24 + i * 13, 30, 5, "#c0568e"); rect(x + 7, 20 + i * 13, 14, 4, "#e07a9e")
      }
      const bx = 640 - cam * 0.4, by = 38 + Math.sin(time * 0.7) * 5
      rect(bx - 9, by, 18, 16, "#ff5d6c"); rect(bx - 6, by - 3, 12, 22, "#ff5d6c"); rect(bx - 2, by - 3, 4, 22, "#ffd93b")
      rect(bx - 3, by + 24, 6, 5, "#6e4b2a")
    },
    hafen: (cam) => {
      const sky = ["#14204a", "#1f3366", "#2f4c85", "#4a6aa0", "#7a86b5", "#c08aa8", "#f0a080", "#ffc48a"]
      sky.forEach((color, i) => rect(0, i * 15, W, 15, color))
      twinkle(30, 40)
      rect(W - 60, 20, 14, 14, "#fff2c8")
      // Meer mit Wellen
      rect(0, 104, W, GROUND - 104, "#1d4f7a")
      for (let i = 0; i < 40; i++) {
        const x = ((i * 47 - cam * 0.3 + time * 8) % (W + 20) + W + 20) % (W + 20) - 10
        rect(x, 108 + (i * 7) % 40, 8, 1, "#5fa8d8")
      }
      // Die Gefängnisinsel in der Ferne
      const ix = 700 - cam * 0.35
      rect(ix - 50, 98, 120, 8, "#2a3350"); rect(ix - 20, 70, 50, 28, "#3a4060"); rect(ix + 14, 46, 14, 52, "#4a4e63")
      rect(ix + 11, 42, 20, 5, "#31344a")
      for (const wx of [-14, -2, 10]) rect(ix + wx, 78, 4, 6, "#ffe66a")
      const sweep = Math.sin(time * 0.8) * 60
      ctx.fillStyle = "rgba(255,245,170,.16)"
      ctx.beginPath(); ctx.moveTo(ix + 21, 48); ctx.lineTo(ix + 21 + sweep - 14, 104); ctx.lineTo(ix + 21 + sweep + 14, 104); ctx.fill()
      // Leuchtturm und Schiffe
      const lx = 1100 - cam * 0.5
      rect(lx, 50, 12, 54, "#eef1f6"); for (let y = 58; y < 104; y += 12) rect(lx, y, 12, 5, "#e74c3c")
      rect(lx - 2, 44, 16, 6, "#31344a"); if (Math.floor(time * 2) % 2) rect(lx + 2, 45, 8, 4, "#ffe66a")
      for (let i = 0; i < 2; i++) {
        const sx = ((i * 300 + time * (6 + i * 3) - cam * 0.45) % (W + 120) + W + 120) % (W + 120) - 60, sy = 96 + i * 8
        rect(sx, sy, 40, 6, i ? "#e9edf5" : "#c0392b"); rect(sx + 8, sy - 8, 18, 8, "#fff"); rect(sx + 12, sy - 14, 4, 6, "#333")
      }
      // Kräne
      for (const cx of [150, 520]) {
        const x = cx - cam * 0.6
        rect(x, 60, 4, 44, "#e67e22"); rect(x - 20, 60, 50, 3, "#e67e22"); rect(x + 24, 63, 1, 18, "#333")
      }
    },
    nacht: (cam) => {
      const sky = ["#05031a", "#0a0828", "#110d38", "#171248", "#1d1756", "#241b62", "#2b1f6a", "#33246f"]
      sky.forEach((color, i) => rect(0, i * 20, W, 20, color))
      for (let i = 0; i < 120; i++) {
        const bright = (time * (1 + i % 3) + i) % 4 > 0.5
        rect(((i * 53 - cam * 0.05) % (W + 40) + W + 40) % (W + 40), (i * 31) % 110, 1, 1, bright ? "#fff" : "#8a86c8")
      }
      // Polarlicht
      for (let x = 0; x < W; x += 3) {
        const y = 30 + Math.sin(x * 0.03 + time * 0.6) * 10 + Math.sin(x * 0.011 - time * 0.3) * 8
        ctx.fillStyle = "rgba(95,242,170,.18)"; ctx.fillRect(x, y, 3, 22)
        ctx.fillStyle = "rgba(255,93,208,.10)"; ctx.fillRect(x, y + 18, 3, 10)
      }
      rect(60 - cam * 0.05, 20, 16, 16, "#f5f1d8"); rect(66 - cam * 0.05, 24, 3, 3, "#d8d2b0")
      // Sternschnuppe
      const t = time % 7
      if (t < 0.8) for (let k = 0; k < 10; k++) rect(W - t * 260 + k * 3, 20 + t * 60 - k, 2, 1, "#fff")
      // Bäume
      for (const [speed, color] of [[0.3, "#1a1440"], [0.6, "#100c2a"]]) {
        for (let i = 0; i < 40; i++) {
          const x = i * 44 - cam * speed
          if (x < -40 || x > W + 10) continue
          const h = 30 + (i * 17) % 26
          rect(x + 8, GROUND - 10, 4, 10, color)
          for (let k = 0; k < 5; k++) rect(x + k * 2, GROUND - h + k * 6, 20 - k * 4, 6, color)
        }
      }
    },
  }

  // --- Gebäude ---
  const building = {
    quiz: (x, s) => {
      rect(x, 82, s.w, 70, "#3a1670"); rect(x - 4, 76, s.w + 8, 8, "#ff3d81")
      for (let i = 0; i < 12; i++) rect(x + i * 8, 78, 3, 3, (Math.floor(time * 4) + i) % 2 ? "#fff" : "#ffd93b")
      rect(x + 8, 92, s.w - 16, 22, "#12082a")
      text("?  !  ?", x + s.w / 2, 108, 18, Math.floor(time * 2) % 2 ? "#ffd93b" : "#5ff2ff")
      rect(x + 36, 122, 20, 30, "#ffd93b"); rect(x + 45, 122, 2, 30, "#a8741a")
    },
    boutique: (x, s) => {
      rect(x, 94, s.w, 58, "#1f8a8a")
      for (let i = 0; i < s.w; i += 12) { rect(x + i, 90, 6, 10, "#fff"); rect(x + i + 6, 90, 6, 10, "#ff5d6c") }
      rect(x + 6, 108, 26, 30, "#bff4ff"); ctx.drawImage(hero[0], x + 13, 118)
      rect(x + 38, 118, 18, 34, "#7a4a22"); rect(x + 52, 134, 2, 3, "#ffd93b")
    },
    missions: (x, s) => {
      rect(x + 4, 104, 4, 48, "#6e4b2a"); rect(x + s.w - 8, 104, 4, 48, "#6e4b2a")
      rect(x, 92, s.w, 44, "#8a5a2b"); rect(x + 3, 95, s.w - 6, 38, "#c9a36a")
      const papers = [[6, 99, "#fff"], [24, 101, "#fff6b0"], [42, 98, "#bff4ff"], [12, 116, "#ffd7ef"], [34, 117, "#fff"]]
      for (const [px, py, color] of papers) { rect(x + px, py, 13, 14, color); rect(x + px + 5, py - 1, 3, 2, "#e74c3c") }
      if (data.quest_open) { rect(x + s.w - 6, 84, 8, 8, Math.floor(time * 3) % 2 ? "#ffd93b" : "#ff3d81"); text("!", x + s.w - 2, 91, 12, "#000") }
    },
    records: (x, s) => {
      rect(x + 6, 120, 5, 32, "#6e4b2a"); rect(x + s.w - 11, 120, 5, 32, "#6e4b2a")
      rect(x, 94, s.w, 34, "#8a5a2b"); rect(x + 4, 98, s.w - 8, 26, "#f0dcb4")
      for (let i = 0; i < 3; i++) rect(x + 10, 102 + i * 7, s.w - 20 - i * 8, 3, ["#c99a00", "#888", "#a86a32"][i])
    },
    jump: (x, s) => {
      rect(x, 80, s.w, 72, "#14532d"); rect(x - 3, 74, s.w + 6, 8, "#2ecc71")
      text("JUMP", x + s.w / 2, 100, 20, Math.floor(time * 3) % 2 ? "#ffd93b" : "#7be08a")
      for (let i = 0; i < 3; i++) rect(x + 8 + i * 24, 108, 18, 22, "#0b2a17")
      const hop = Math.abs(Math.sin(time * 4)) * 8
      rect(x + 31, 118 - hop, 6, 8, "#ffd93b")
      rect(x + 34, 132, 16, 20, "#ffd93b"); rect(x + 41, 132, 2, 20, "#a8741a")
    },
    prison: (x, s) => {
      rect(x, 140, s.w, 6, "#6b4a2a")
      for (let i = 0; i < s.w; i += 18) rect(x + i, 146, 3, 6, "#4a3420")
      const bob = Math.sin(time * 1.5) * 1.5
      rect(x + 30, 128 + bob, 56, 10, "#e9edf5"); rect(x + 36, 120 + bob, 26, 8, "#fff"); rect(x + 40, 122 + bob, 6, 4, "#5ff2ff")
      rect(x + 30, 136 + bob, 56, 3, "#e74c3c"); rect(x + 70, 112 + bob, 3, 16, "#888")
      rect(x + s.w - 10, 104, 4, 36, "#6e4b2a"); rect(x + s.w - 22, 98, 28, 10, "#f0dcb4")
      text("KNAST", x + s.w - 8, 106, 10, "#4a4e63")
    },
    trophies: (x, s) => {
      rect(x, 100, s.w, 52, "#3d4157"); rect(x + 6, 80, s.w - 12, 22, "#5b6078")
      rect(x + 16, 70, s.w - 32, 12, "#6b7090")
      ctx.save(); ctx.translate(x + s.w / 2, 82); ctx.rotate(-0.5); rect(-4, -26, 8, 26, "#9aa3c0"); ctx.restore()
      for (let i = 0; i < 4; i++) rect(x + 8 + i * 18, 112, 10, 10, (Math.floor(time * 2) + i) % 3 ? "#ffd93b" : "#fff6b0")
      rect(x + s.w / 2 - 9, 128, 18, 24, "#ffd93b"); rect(x + s.w / 2, 128, 2, 24, "#a8741a")
    },
  }
  const labelTop = { quiz: 70, boutique: 84, missions: 84, records: 88, jump: 68, prison: 94, trophies: 62 }

  const person = (images, x, y, face, index) => {
    const image = images[index]
    ctx.save()
    ctx.translate(Math.round(x), Math.round(y - image.height))
    ctx.scale(face, 1)
    ctx.drawImage(image, -image.width / 2, 0)
    ctx.restore()
  }

  const draw = () => {
    const m = map()
    const cam = camera()
    backgrounds[m.theme](cam)
    // Boden
    const ground = { abend: ["#7d6aa8", "#2a1c46", "#43306b"], hafen: ["#a8743f", "#6b4a2a", "#5a3a1e"],
                     nacht: ["#3e8a5a", "#14301f", "#1f4a2f"] }[m.theme]
    rect(0, GROUND, W, 6, ground[0])
    rect(0, GROUND + 6, W, H - GROUND - 6, ground[1])
    for (let x = -(cam % 24); x < W; x += 24) { rect(x, GROUND + 6, 12, 2, ground[2]); rect(x + 8, GROUND + 18, 14, 2, ground[2]) }
    for (let lx = 30; lx < m.width; lx += 150) {
      const x = lx - cam
      if (x < -20 || x > W + 20) continue
      rect(x, 112, 2, 40, "#14082a"); rect(x - 3, 108, 8, 6, "#ffe9a8")
      ctx.fillStyle = "rgba(255,233,168,.14)"; ctx.fillRect(x - 11, 104, 24, 14)
    }
    if (m.theme === "abend") {
      const fx = 470 - cam
      rect(fx - 22, 144, 44, 8, "#9aa3c0"); rect(fx - 18, 142, 36, 3, "#5ff2ff"); rect(fx - 3, 128, 6, 16, "#9aa3c0")
      for (let i = 0; i < 14; i++) {
        const t = (time * 0.9 + i / 14) % 1, side = i % 2 ? 1 : -1
        rect(fx + side * t * (8 + i % 5 * 2), 126 - Math.sin(t * Math.PI) * 18 + t * 16, 2, 2, "#bff4ff")
      }
    }
    // Wegweiser an den Rändern
    if (m.left) text("< " + data.maps[m.left].name, 6 - cam, GROUND - 6, 11, "#fff", "left")
    if (m.right) text(data.maps[m.right].name + " >", m.width - 6 - cam, GROUND - 6, 11, "#fff", "right")
    for (const s of m.stations) {
      const x = s.x - cam
      if (x < -s.w - 20 || x > W + 20) continue
      building[s.id](x, s)
      text(s.name, x + s.w / 2, labelTop[s.id], 12, near === s ? "#ffd93b" : "#fff")
    }
    for (const [x, y] of m.crates) {
      rect(x - cam, y, 20, 8, "#a8693a"); rect(x - cam, y, 20, 2, "#d9975a"); rect(x - cam + 9, y + 2, 2, 6, "#6e4b2a")
    }
    const mine = got()
    m.stars.forEach(([x, y], i) => {
      if (mine.includes(i)) return
      const sx = x - cam, sy = y + Math.sin(time * 3 + i) * 2
      rect(sx - 1, sy - 4, 3, 9, "#ffd93b"); rect(sx - 4, sy - 1, 9, 3, "#ffd93b"); rect(sx - 1, sy - 1, 3, 3, "#fff")
    })
    people.filter((n) => n.map === memory.map).forEach((n, i) => {
      const x = n.x + Math.sin(time * 0.5 + i * 2) * n.range
      const talking = Math.abs(p.x - x) < 28
      const walk = talking ? 0 : [1, 0, 2, 0][Math.floor(time * 6) % 4]
      const face = talking ? (p.x < x ? -1 : 1) : (Math.cos(time * 0.5 + i * 2) < 0 ? -1 : 1)
      person(n.images, x - cam, GROUND, face, walk)
      text(n.name, x - cam, GROUND + 14, 10, "#bfb3e6")
      if (talking) {
        const line = n.lines[Math.floor(time / 3) % n.lines.length]
        ctx.font = '11px "VT323", monospace'
        const w = Math.min(W - 4, ctx.measureText(line).width + 8)
        const bx = Math.max(w / 2 + 2, Math.min(W - w / 2 - 2, x - cam))
        rect(bx - w / 2, 114, w, 14, "#12082a")
        text(line, bx, 124, 11, "#fff")
      }
    })
    // Mitspieler: gleiten weich zur zuletzt gemeldeten Stelle
    friends.forEach((f) => {
      if (f.place || f.map !== memory.map) return
      const at = memory.friends[f.id] || (memory.friends[f.id] = { x: f.x, y: f.y })
      const dx = f.x - at.x
      at.x += dx * 0.08
      at.y += (f.y - at.y) * 0.2
      const walk = Math.abs(dx) > 2 ? [1, 0, 2, 0][Math.floor(time * 9) % 4] : 0
      person(f.images, at.x - cam, at.y, f.face, walk)
      text(f.name, at.x - cam, at.y - 21, 10, "#5ff2ff")
    })
    // Wer in einem Gebäude ist, steht als Hinweis darüber
    for (const s of m.stations) {
      const inside = friends.filter((f) => f.place === s.id).map((f) => f.name)
      const sign = data.signs[s.id]
      if (sign) {
        const x = s.x + s.w / 2 - cam
        rect(x - 17, 44, 34, 18, Math.floor(time * 3) % 2 ? "#ff3d81" : "#12082a")
        text(sign, x, 58, 16, "#ffd93b")
      }
      if (inside.length) text(inside.join(", ") + " ist hier", s.x + s.w / 2 - cam, sign ? 40 : 60, 10, "#5ff2ff")
    }
    person(hero, p.x - cam, p.y, p.face, frame)
    text(data.name, p.x - cam, p.y - 21, 10, "#ffd93b")
    if (near) text("[E] " + near.name, W / 2, GROUND + 24, 13, "#fff")
    // Feuerwerk und Funken
    for (const f of memory.fx) rect(f.x - cam, f.y, f.rocket ? 2 : 2, f.rocket ? 3 : 2, f.color)
    const show = memory.show
    if (show && show.map === memory.map && time < show.until) {
      const pulse = Math.floor(time * 4) % 2
      rect(0, 64, W, 30, "rgba(0,0,0,.45)")
      text("ALLE STERNE!", W / 2, 84, 24, pulse ? "#ffd93b" : "#fff")
    }
    rect(0, 0, W, 15, "rgba(0,0,0,.35)")
    text(m.name, 6, 12, 13, "#fff", "left")
    const all = mine.length === m.stars.length
    text("STERNE " + mine.length + "/" + m.stars.length + (all ? " *" : ""), W - 6, 12, 13, all ? "#7be08a" : "#ffd93b", "right")
  }

  let request
  const loop = (now) => {
    const box = canvas.getBoundingClientRect()
    if (box.height) {
      W = Math.round(box.width / box.height * H)
      if (canvas.width !== W * 3) { canvas.width = W * 3; canvas.height = H * 3 }
      ctx.setTransform(3, 0, 0, 3, 0, 0)
      ctx.imageSmoothingEnabled = false
    }
    const dt = Math.min(0.033, (now - (last || now)) / 1000)
    last = now
    if (!paused) { update(dt); share(); fireworks(dt) }
    draw()
    request = requestAnimationFrame(loop)
  }
  request = requestAnimationFrame(loop)

  const stop = () => {
    cancelAnimationFrame(request)
    window.removeEventListener("keydown", onKey, true)
    window.removeEventListener("keyup", onKey, true)
    window.removeEventListener("blur", release)
  }
  running.set(parentElement, stop)
  return stop
}
"""

_WORLD = st.components.v2.component("pippop_welt", html=HTML, css=CSS, js=JS)


@functools.cache
def _neighbours():
    result = []
    for name, look, map_id, x, walk_range, lines in NEIGHBOURS:
        pictures, colors = avatar.frames(look)
        result.append({"name": name, "frames": pictures, "colors": colors, "map": map_id, "x": x,
                       "range": walk_range, "lines": lines})
    return result


def _maps():
    result = {}
    for map_id, info in MAPS.items():
        stations = [{"id": key, "x": x, "w": width, "name": name} for key, x, width, name in info["stations"]]
        result[map_id] = {**info, "stations": stations}
    return result


def world(name, look, on_enter, on_move, on_star, friends=(), signs=None, stars=None, quest_open=False):
    """Zeigt die Welt.

    on_enter: man betritt etwas (siehe entered()). on_move: neue Position (siehe position()).
    on_star: ein Stern wurde gesammelt (siehe star()). stars: schon gesammelte Sterne {Karte: [Nummern]}.
    friends: [(id, name, figur, x, y, blickrichtung, gebäude, karte)]. signs: z. B. {"quiz": "1/2"}.
    """
    frames, colors = avatar.frames(look)
    others = []
    for friend_id, friend_name, friend_look, x, y, face, place, map_id in friends:
        pictures, friend_colors = avatar.frames(friend_look)
        others.append({"id": friend_id, "name": friend_name, "frames": pictures, "colors": friend_colors,
                       "x": x, "y": y, "face": face, "place": place, "map": map_id})
    _WORLD(key="welt", on_enter_change=on_enter, on_pos_change=on_move, on_star_change=on_star,
           data={"name": name, "frames": frames, "colors": colors, "neighbours": _neighbours(), "maps": _maps(),
                 "friends": others, "signs": signs or {}, "stars": stars or {}, "quest_open": quest_open})


def _value(name):
    value = st.session_state.get("welt")
    if isinstance(value, dict):
        return value.get(name)
    return getattr(value, name, None)


def position():
    """Die zuletzt gemeldete eigene Position [x, y, blickrichtung, karte]."""
    return _value("pos")


def entered():
    """Welches Gebäude gerade betreten wurde (im Callback von world() aufrufen)."""
    return _value("enter")


def star():
    """Der gerade gesammelte Stern als (Karte, Nummer)."""
    value = _value("star")
    if not value:
        return None
    map_id, number = value.split(":")
    return map_id, int(number)
