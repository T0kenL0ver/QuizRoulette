"""Die begehbare Pippop-Welt.

Bewegung braucht 60 Bilder pro Sekunde direkt im Browser, darum ist dieses Spielfeld
in JavaScript gezeichnet (Canvas). Python sagt nur, wie die Figuren aussehen, und
erfährt, welches Gebäude betreten wird.
"""

import streamlit as st

from my_first_app import avatar

# Bewohner der Welt: (Name, Figur, Position, Laufweite, Sätze)
NEIGHBOURS = [
    ("Mimi", "1,4,4,1,0,3,0", 105, 25, ["Willkommen in Pippop!", "Lauf zur Quiznight und drück E."]),
    ("Bruno", "0,1,0,0,2,0,1", 520, 40, ["Jump World wird gerade gebaut.", "Vorsicht, Baustelle!"]),
    ("Kommissar Knut", "0,0,0,0,3,1,0", 690, 30, ["Aus dem Turm ist noch keiner raus ...", "Bald gibt es dort eine Geschichte."]),
    ("Nova", "5,5,0,0,5,0,2", 880, 35, ["Siehst du die Sterne? Spring!", "Sammle alle zehn."]),
]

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
    <button data-do="music">Musik an / aus</button>
    <button data-do="boutique">Figur ändern</button>
    <button data-do="rename">Name ändern</button>
  </div>
  <div class="pad">
    <div><button data-hold="left">&lt;</button><button data-hold="right">&gt;</button></div>
    <div><button data-do="pause">II</button><button data-do="use">E</button><button data-hold="jump">SPRUNG</button></div>
  </div>
  <div class="help">A / D laufen · Leertaste springen · E eintreten · ESC Pause</div>
</div>
"""

JS = """
const WORLD = 1080, H = 180, GROUND = 152
const STATIONS = [
  { id: "quiz",     x: 190, w: 92, name: "QUIZNIGHT" },
  { id: "boutique", x: 330, w: 62, name: "BOUTIQUE" },
  { id: "jump",     x: 590, w: 80, name: "JUMP WORLD" },
  { id: "prison",   x: 760, w: 90, name: "PRISON BREAK" },
  { id: "records",  x: 975, w: 54, name: "REKORDE" },
]
const CRATES = [[250, 128], [272, 108], [455, 124], [660, 122], [685, 102], [895, 120]]
const STARS = [[135, 128], [260, 108], [282, 86], [420, 100], [466, 100], [540, 126], [670, 100], [695, 78],
               [906, 94], [1050, 124]]
const running = new WeakMap()
// Bleibt erhalten, wenn man ein Gebäude betritt und zurückkommt
const memory = window.pippop || (window.pippop = {})
memory.hero = memory.hero || { x: 60, y: GROUND, vx: 0, vy: 0, ground: true, face: 1 }
memory.held = memory.held || { left: false, right: false, jump: false }
memory.stars = memory.stars || []
memory.friends = memory.friends || {}
memory.time = memory.time || 0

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
  const held = memory.held
  const p = memory.hero
  let paused = !!memory.paused, near = null, frame = 0, time = memory.time, last = 0, W = 320
  pause.classList.toggle("open", paused)

  const rect = (x, y, w, h, color) => { ctx.fillStyle = color; ctx.fillRect(Math.round(x), Math.round(y), w, h) }
  const text = (value, x, y, size, color) => {
    ctx.font = size + 'px "VT323", monospace'
    ctx.textAlign = "center"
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
  const KEYS = { KeyA: "left", ArrowLeft: "left", KeyD: "right", ArrowRight: "right", Space: "jump", KeyW: "jump" }
  const onKey = (event) => {
    if (event.ctrlKey || event.metaKey || event.altKey) return
    const path = event.composedPath()
    if (path.some((el) => el.tagName === "INPUT" || el.tagName === "TEXTAREA")) return
    const down = event.type === "keydown"
    const key = KEYS[event.code]
    if (key) held[key] = down
    else if (event.code === "KeyE" && down && !event.repeat) act("use")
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
    const where = [Math.round(p.x), Math.round(p.y), p.face]
    if (now - (memory.sentAt || 0) > 400 && String(where) !== memory.sent) {
      memory.sentAt = now
      memory.sent = String(where)
      setStateValue("pos", where)
    }
  }

  // --- Bewegung ---
  const update = (dt) => {
    time += dt
    memory.time = time
    p.vx = ((held.right ? 1 : 0) - (held.left ? 1 : 0)) * 95
    if (p.vx) p.face = Math.sign(p.vx)
    if (held.jump && p.ground) { p.vy = -215; p.ground = false }
    p.vy += 620 * dt
    const before = p.y
    p.x = Math.max(8, Math.min(WORLD - 8, p.x + p.vx * dt))
    p.y += p.vy * dt
    p.ground = false
    if (p.y >= GROUND) { p.y = GROUND; p.vy = 0; p.ground = true }
    for (const [x, y] of CRATES) {
      // Nur von oben landet man auf einer Kiste
      if (p.vy >= 0 && before <= y && p.y >= y && p.x > x - 6 && p.x < x + 26) { p.y = y; p.vy = 0; p.ground = true }
    }
    STARS.forEach(([x, y], i) => {
      if (!memory.stars.includes(i) && Math.abs(p.x - x) < 9 && Math.abs(p.y - 9 - y) < 14) memory.stars.push(i)
    })
    near = STATIONS.find((s) => p.x > s.x - 6 && p.x < s.x + s.w + 6) || null
    frame = !p.ground ? 1 : p.vx ? [1, 0, 2, 0][Math.floor(time * 9) % 4] : 0
  }

  // --- Zeichnen ---
  const background = (cam) => {
    const sky = ["#1a0f4a", "#2d1664", "#4e1f75", "#7d2a7c", "#b53d73", "#e45d5e", "#ff8a4c", "#ffb85a"]
    sky.forEach((color, i) => rect(0, i * 20, W, 20, color))
    for (let i = 0; i < 50; i++) {
      if ((time * 2 + i) % 5 > 0.6) rect(((i * 67) % (W + 40)), (i * 23) % 60, 1, 1, "#fff")
    }
    // Riesenrad in der Ferne
    const wx = 420 - cam * 0.3, wy = 80
    rect(wx - 14, wy, 3, 62, "#3b1d5c"); rect(wx + 11, wy, 3, 62, "#3b1d5c")
    for (let i = 0; i < 12; i++) {
      const a = time * 0.25 + i * Math.PI / 6
      for (let r = 6; r < 40; r += 5) rect(wx + Math.cos(a) * r, wy + Math.sin(a) * r, 1, 1, "#6b3a8a")
      rect(wx + Math.cos(a) * 42 - 2, wy + Math.sin(a) * 42 - 2, 5, 5, ["#ff5dd0", "#ffd93b", "#5ff2ff"][i % 3])
    }
    // Stadt in zwei Ebenen (Tiefenwirkung)
    for (const [speed, color, base] of [[0.25, "#4a2166", 40], [0.55, "#2b1348", 22]]) {
      for (let i = 0; i < 40; i++) {
        const x = i * 34 - cam * speed
        if (x < -34 || x > W) continue
        const h = base + (i * 37) % 34
        rect(x, GROUND - h, 30, h, color)
        for (let y = 6; y < h - 6; y += 9) rect(x + 5 + (i * y) % 18, GROUND - h + y, 3, 3, "#ffb347")
      }
    }
    // Wolken, Vögel und ein Heißluftballon
    for (let i = 0; i < 4; i++) {
      const x = ((i * 130 + time * (4 + i)) % (W + 60)) - 40
      rect(x, 24 + i * 13, 30, 5, "#c0568e"); rect(x + 7, 20 + i * 13, 14, 4, "#e07a9e")
    }
    for (let i = 0; i < 3; i++) {
      const x = W - ((time * 22 + i * 14) % (W + 90)), y = 34 + i * 5, flap = Math.floor(time * 6 + i) % 2
      rect(x, y + flap, 3, 1, "#14082a"); rect(x + 3, y + 1, 2, 1, "#14082a"); rect(x + 5, y + flap, 3, 1, "#14082a")
    }
    const bx = 640 - cam * 0.4, by = 38 + Math.sin(time * 0.7) * 5
    rect(bx - 9, by, 18, 16, "#ff5d6c"); rect(bx - 6, by - 3, 12, 22, "#ff5d6c"); rect(bx - 2, by - 3, 4, 22, "#ffd93b")
    rect(bx - 3, by + 24, 6, 5, "#6e4b2a")
  }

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
    jump: (x, s) => {
      for (let i = 0; i < 4; i++) rect(x + i * 18, 136 - i * 18, 22, 6, ["#2ecc71", "#5ff2ff", "#ffd93b", "#ff5dd0"][i])
      rect(x, 142, 6, 10, "#888"); rect(x + s.w - 6, 90, 6, 62, "#888")
      for (let i = 0; i < s.w; i += 10) rect(x + i, 146, 5, 6, i % 20 ? "#ffd93b" : "#111")
    },
    prison: (x, s) => {
      rect(x, 96, s.w, 56, "#4a4e63")
      for (let i = 0; i < s.w; i += 14) rect(x + i, 90, 8, 6, "#4a4e63")
      rect(x + s.w - 26, 58, 24, 94, "#5b6078"); rect(x + s.w - 30, 52, 32, 8, "#31344a")
      for (const wx of [8, 28, 48]) {
        rect(x + wx, 108, 10, 12, "#12141f"); rect(x + wx + 3, 108, 1, 12, "#9aa"); rect(x + wx + 6, 108, 1, 12, "#9aa")
      }
      rect(x + 18, 126, 18, 26, "#22160f")
      // Suchscheinwerfer
      const sweep = Math.sin(time * 0.9) * 55
      ctx.fillStyle = "rgba(255,245,170,.22)"
      ctx.beginPath()
      ctx.moveTo(x + s.w - 14, 66); ctx.lineTo(x + 20 + sweep - 16, GROUND); ctx.lineTo(x + 20 + sweep + 16, GROUND)
      ctx.fill()
      rect(x + s.w - 19, 63, 10, 8, "#ffe66a")
    },
    records: (x, s) => {
      rect(x + 6, 120, 5, 32, "#6e4b2a"); rect(x + s.w - 11, 120, 5, 32, "#6e4b2a")
      rect(x, 94, s.w, 34, "#8a5a2b"); rect(x + 4, 98, s.w - 8, 26, "#f0dcb4")
      for (let i = 0; i < 3; i++) rect(x + 10, 102 + i * 7, s.w - 20 - i * 8, 3, ["#c99a00", "#888", "#a86a32"][i])
    },
  }

  const person = (images, x, y, face, index) => {
    const image = images[index]
    ctx.save()
    ctx.translate(Math.round(x), Math.round(y - image.height))
    ctx.scale(face, 1)
    ctx.drawImage(image, -image.width / 2, 0)
    ctx.restore()
  }

  const draw = () => {
    const cam = Math.round(Math.max(0, Math.min(WORLD - W, p.x - W / 2)))
    background(cam)
    // Boden mit Gehweg
    rect(0, GROUND, W, 6, "#7d6aa8")
    rect(0, GROUND + 6, W, H - GROUND - 6, "#2a1c46")
    for (let x = -(cam % 24); x < W; x += 24) { rect(x, GROUND + 6, 12, 2, "#43306b"); rect(x + 8, GROUND + 18, 14, 2, "#43306b") }
    // Laternen
    for (let lx = 30; lx < WORLD; lx += 150) {
      const x = lx - cam
      rect(x, 112, 2, 40, "#14082a"); rect(x - 3, 108, 8, 6, "#ffe9a8")
      ctx.fillStyle = "rgba(255,233,168,.14)"; ctx.fillRect(x - 11, 104, 24, 14)
    }
    // Brunnen
    const fx = 470 - cam
    rect(fx - 22, 144, 44, 8, "#9aa3c0"); rect(fx - 18, 142, 36, 3, "#5ff2ff"); rect(fx - 3, 128, 6, 16, "#9aa3c0")
    for (let i = 0; i < 14; i++) {
      const t = (time * 0.9 + i / 14) % 1, side = i % 2 ? 1 : -1
      rect(fx + side * t * (8 + i % 5 * 2), 126 - Math.sin(t * Math.PI) * 18 + t * 16, 2, 2, "#bff4ff")
    }
    for (const s of STATIONS) {
      const x = s.x - cam
      if (x < -s.w - 20 || x > W + 20) continue
      building[s.id](x, s)
      const top = { quiz: 70, boutique: 84, jump: 70, prison: 46, records: 88 }[s.id]
      text(s.name, x + s.w / 2, top, 12, near === s ? "#ffd93b" : "#fff")
    }
    for (const [x, y] of CRATES) {
      rect(x - cam, y, 20, 8, "#a8693a"); rect(x - cam, y, 20, 2, "#d9975a"); rect(x - cam + 9, y + 2, 2, 6, "#6e4b2a")
    }
    STARS.forEach(([x, y], i) => {
      if (memory.stars.includes(i)) return
      const sx = x - cam, sy = y + Math.sin(time * 3 + i) * 2
      rect(sx - 1, sy - 4, 3, 9, "#ffd93b"); rect(sx - 4, sy - 1, 9, 3, "#ffd93b"); rect(sx - 1, sy - 1, 3, 3, "#fff")
    })
    people.forEach((n, i) => {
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
      if (f.place) return
      const at = memory.friends[f.id] || (memory.friends[f.id] = { x: f.x, y: f.y })
      const dx = f.x - at.x
      at.x += dx * 0.08
      at.y += (f.y - at.y) * 0.2
      const walk = Math.abs(dx) > 2 ? [1, 0, 2, 0][Math.floor(time * 9) % 4] : 0
      person(f.images, at.x - cam, at.y, f.face, walk)
      text(f.name, at.x - cam, at.y - 21, 10, "#5ff2ff")
    })
    // Wer in einem Gebäude ist, steht als Hinweis darüber
    for (const s of STATIONS) {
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
    if (near) text("[E] " + near.name + " betreten", W / 2, GROUND + 24, 13, "#fff")
    ctx.textAlign = "left"
    ctx.font = '13px "VT323", monospace'
    ctx.fillStyle = "#ffd93b"
    ctx.fillText("STERNE " + memory.stars.length + "/" + STARS.length, 6, 13)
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
    if (!paused) { update(dt); share() }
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


def world(name, look, on_enter, on_move, friends=(), signs=None):
    """Zeigt die Welt.

    on_enter: man betritt etwas (siehe entered()). on_move: neue Position (siehe position()).
    friends: [(id, name, figur, x, y, blickrichtung, gebäude)]. signs: z. B. {"quiz": "1/2"}.
    """
    frames, colors = avatar.frames(look)
    neighbours = []
    for neighbour_name, neighbour_look, x, walk_range, lines in NEIGHBOURS:
        pictures, neighbour_colors = avatar.frames(neighbour_look)
        neighbours.append({"name": neighbour_name, "frames": pictures, "colors": neighbour_colors,
                           "x": x, "range": walk_range, "lines": lines})
    others = []
    for friend_id, friend_name, friend_look, x, y, face, place in friends:
        pictures, friend_colors = avatar.frames(friend_look)
        others.append({"id": friend_id, "name": friend_name, "frames": pictures, "colors": friend_colors,
                       "x": x, "y": y, "face": face, "place": place})
    _WORLD(key="welt", on_enter_change=on_enter, on_pos_change=on_move,
           data={"name": name, "frames": frames, "colors": colors, "neighbours": neighbours,
                 "friends": others, "signs": signs or {}})


def position():
    """Die zuletzt gemeldete eigene Position [x, y, blickrichtung]."""
    value = st.session_state.get("welt")
    if isinstance(value, dict):
        return value.get("pos")
    return getattr(value, "pos", None)


def entered():
    """Welches Gebäude gerade betreten wurde (im Callback von world() aufrufen)."""
    value = st.session_state.get("welt")
    if isinstance(value, dict):
        return value.get("enter")
    return getattr(value, "enter", None)
