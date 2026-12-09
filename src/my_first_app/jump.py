"""Jump World: ein Jump-and-Run mit Leveln, Münzen, Geheimnissen und Rekorden.

Ein Level ist ein Bild aus Buchstaben. So baust du ganz einfach neue Level:

    .  Luft             #  Boden / Wand       %  falsche Wand (man läuft hindurch!)
    =  Plattform (von unten durchspringbar)   M  bewegliche Plattform
    ^  Stacheln         ~  Wasser / Lava      B  Sprungpilz
    o  Münze            *  geheimer Kristall  E  Gegner (draufspringen besiegt ihn)
    S  Start            C  Zwischenstation    F  Ziel

Jedes Level ist 15 Zeilen hoch. Der Test `test_jump_levels_can_be_finished` prüft,
ob man das Ziel und alle Münzen erreichen kann.
Gelaufen und gesprungen wird im Browser (JavaScript), weil das 60-mal pro Sekunde passiert.
"""

import json

import streamlit as st

from my_first_app import avatar

LEVELS = [
    {
        "name": "Erste Schritte", "theme": "wiese",
        "hint": "Lauf, spring und sammle Münzen. Grüne Pilze springen dich hoch.",
        "map": [
            "............................................................................................",
            "............................................................................................",
            "............................................................................................",
            "......................................................................o.....................",
            "............................................................................................",
            "......................................................................o.....................",
            "..............................................................*.............................",
            "............................................................====......o.....................",
            "............................oooo............................................................",
            "..............oo......o.....====............oo..............................................",
            ".....................o.o..................................#.................................",
            "..............##.........................................##.................................",
            "..S...ooooo...##.................E.....C...........^^...###...........B......E..oooo....F...",
            "#####################...###################....################...##########################",
            "#####################~~~###################~~~~################~~~##########################",
        ],
    },
    {
        "name": "Hügelhopser", "theme": "wiese",
        "hint": "Manche Wände sind nicht echt. Schau genau hin.",
        "map": [
            "....................................................................................................................",
            "....................................................................................................................",
            "....................................................................................................................",
            "....................................................................................................................",
            "....................................................................................................................",
            "........................................................................................................oooo........",
            "........................................................................................................====........",
            "............................ooo................ooooooo..............................................................",
            ".................oooo.......===..............................ooooo.........ooooo....................................",
            ".......................E......................M..............=====............................oo....................",
            "...............############.........^^....C.............................%%######.............====...................",
            "............###############.....#############...........................%%######....................................",
            "..S..oooo...###############.....#############...............E.....E.....%*######.....C...............B.......E..F...",
            "###########################.....#############...........#####################################....###################",
            "###########################~~~~~#############~~~~~~~~~~~#####################################~~~~###################",
        ],
    },
    {
        "name": "Kristallhöhle", "theme": "hoehle",
        "hint": "Niedrige Decken und Stacheln. Lieber vorsichtig springen.",
        "map": [
            "######################################################################################################################",
            "######################################################################################################################",
            "............#######.................................#########.........................................................",
            "............#######.................................#########.........................................................",
            "............#######.................................#########.........................................................",
            "............#######.................................%%#######.......................................oo................",
            "............#######.................................%*#######......................................====...............",
            "............#######.................................%%#######...........................oooo..........................",
            "..........................ooooo................==...#########.oooooooo..................====..........................",
            "..........................=====...........oo........................................###...............................",
            "..........................................==..................M.....................###...............................",
            "............ooooooo.............................................................##..###...............................",
            "..S..ooooo..................E.......C.............^....E....................C...##..###..........E..B..E..ooooo...F...",
            "###################^^^###################......##############..........################......#########################",
            "###################^^^###################~~~~~~##############~~~~~~~~~~################~~~~~~#########################",
        ],
    },
    {
        "name": "Lavafluss", "theme": "hoehle",
        "hint": "Bewegliche Plattformen tragen dich über die Lava.",
        "map": [
            "############################################################################################################################",
            "............................................................................................................................",
            "............................................................................................................................",
            "............................................................................................................................",
            "............................................................................................................................",
            ".....................................................ooooooooo.................................*............................",
            ".............................................................................................=====..........................",
            "....................................oo....................M.................................................................",
            "...............oooooo...............==............................ooooooo............................ooooooo................",
            "....................................................M.............=======...........==......................................",
            "..............M.................==........^...C.............................###......................M......................",
            ".......................................############.........................%%%.==..........................................",
            "..S..ooooo.................E...........############................E...E....%*%...........C....B.................E.oooo..F..",
            "#############..........########........############............################........#############.........###############",
            "#############~~~~~~~~~~########~~~~~~~~############~~~~~~~~~~~~################~~~~~~~~#############~~~~~~~~~###############",
        ],
    },
    {
        "name": "Wolkenturm", "theme": "himmel",
        "hint": "Über den Wolken gibt es keinen Boden. Fall nicht!",
        "map": [
            "........................................................................................................................",
            "........................................................................................................................",
            "........................................................................................................................",
            "..............................................................................................*.........................",
            "................................................oooooo.......................................===........................",
            "................................................======..................................................................",
            "........................oooo............................................................===.............................",
            "........................====............................====.....................................ooooo..................",
            "................................E....................................oooooo........===..................................",
            "..................====.........====............................E...............C................M.......................",
            "........................................C.....................====..M........====.......................................",
            "............====......................====...B..............................................====............E.oooo...F..",
            "..S..oooo...................................===.........................................................################",
            "###########.............................................................................................################",
            "###########.............................................................................................################",
        ],
    },
    {
        "name": "Sternenspitze", "theme": "himmel",
        "hint": "Das letzte Level. Ganz oben wartet die Spitze.",
        "map": [
            "....................................................................................................................................",
            "....................................................................................................................................",
            "....................................................................................................................................",
            "..................................................................*...................................................oooo..........",
            "...............oooo................................oo...........=====.................................................====..........",
            "...............====................................==........................oooooooooooo.................*.........................",
            "...................................................................................M......................==........................",
            "......................E..........oooooo........==......==....................................C......................................",
            ".....................====..................C.................E........====..M..............====.......==......==.............E...F..",
            "..........................=.^.=.M........====..............====...................................E................B......##########",
            "...........B...............===....................................B..............................===..............===.....##########",
            "..........===....................................................===......................................................##########",
            "..S.......................................................................................................................##########",
            "#########.................................................................................................................##########",
            "#########.................................................................................................................##########",
        ],
    },
]

THEME_NAMES = {"wiese": "Wiese", "hoehle": "Höhle", "himmel": "Himmel"}
MOVE_TILES = 5  # so weit fährt eine bewegliche Plattform


def totals(level):
    """(Münzen, Kristalle) in einem Level."""
    rows = LEVELS[level]["map"]
    return sum(r.count("o") for r in rows), sum(r.count("*") for r in rows)


def score(result):
    """Punkte für die Bestenliste: Münzen, Kristalle, Tempo, wenig Fehler."""
    points = result["coins"] * 10 + len(result["gems"]) * 100 + max(0, 200 - int(result["time"])) * 2
    return max(0, points - result["deaths"] * 15)


def crowns(level, best):
    """Bis zu drei Kronen: geschafft, alle Münzen, ohne Fehler."""
    if not best:
        return 0
    coins, _ = totals(level)
    return 1 + (best.get("coins", 0) >= coins) + bool(best.get("perfect"))


def reachable_problems(rows):
    """Grobe Prüfung für Tests: kommt man zum Ziel und an alle Münzen?

    Annahmen: normaler Sprung 3 Felder hoch und bis 5 weit, Sprungpilz 7 hoch.
    """
    height, width = len(rows), len(rows[0])
    problems = [] if all(len(row) == width for row in rows) and height == 15 else ["Level ist nicht 15 x rechteckig"]

    def cell(x, y):
        return rows[y][x] if 0 <= x < width and 0 <= y < height else "."

    floor = set()
    for y, row in enumerate(rows):
        for x, char in enumerate(row):
            if char in "#=":
                floor.add((x, y))
            if char == "M":
                floor.update((x + dx, y) for dx in range(3 + MOVE_TILES))
    standing = {(x, y - 1) for x, y in floor if y > 0 and cell(x, y - 1) not in "#^~"}
    start = next((x, y) for y, row in enumerate(rows) for x, char in enumerate(row) if char == "S")
    goal = next((x, y) for y, row in enumerate(rows) for x, char in enumerate(row) if char == "F")
    seen, todo = {start}, [start]
    while todo:
        x, y = todo.pop()
        up = 7 if cell(x, y) == "B" else 3
        for x2, y2 in standing - seen:
            dy, dx = y2 - y, abs(x2 - x)
            if dy >= -up and dx <= (5 if dy >= -1 else 4) + max(0, dy) // 2 + (2 if up == 7 else 0):
                seen.add((x2, y2))
                todo.append((x2, y2))
    reach = set()
    for x, y in seen:
        up = 9 if cell(x, y) == "B" else 5
        reach.update((x + dx, y + dy) for dx in range(-3, 4) for dy in range(-up, 2))
    if goal not in reach:
        problems.append("Ziel nicht erreichbar")
    problems += [f"{char} bei {x},{y} nicht erreichbar" for y, row in enumerate(rows)
                 for x, char in enumerate(row) if char in "o*" and (x, y) not in reach]
    return problems


CSS = """
.jump { position:relative; user-select:none; -webkit-user-select:none; font-family:"VT323", monospace; color:#fff; }
canvas { display:block; width:100%; height:min(62vh, 470px); min-height:300px; image-rendering:pixelated;
         border:4px solid #fff; box-shadow:0 0 0 4px #2ecc71, 0 0 0 8px #000; box-sizing:border-box; }
button { font-family:inherit; font-size:22px; color:#fff; background:#14532d; border:3px solid #fff;
         box-shadow:0 5px 0 #000; padding:8px 16px; cursor:pointer; touch-action:none; }
button:active { transform:translateY(4px); box-shadow:0 1px 0 #000; }
.pad { display:flex; justify-content:space-between; gap:8px; margin-top:16px; }
.pad div { display:flex; gap:8px; }
.pad button { min-width:62px; min-height:54px; }
.help { text-align:center; font-size:18px; opacity:.85; margin-top:8px; }
.pause { position:absolute; inset:0; background:rgba(8,4,28,.88); display:none; flex-direction:column;
         align-items:center; justify-content:center; gap:14px; }
.pause.open { display:flex; }
.pause button { min-width:220px; }
@media (max-width: 500px) {
  .pad, .pad div { gap:5px; }
  .pad button { min-width:52px; padding:6px 8px; }
}
"""

HTML = """
<div class="jump">
  <canvas aria-label="Jump World"></canvas>
  <div class="pause">
    <div style="font-size:34px;color:#ffd93b">PAUSE</div>
    <button data-do="resume">Weiter</button>
    <button data-do="restart">Neu starten</button>
    <button data-do="quit">Aufgeben</button>
  </div>
  <div class="pad">
    <div><button data-hold="left">&lt;</button><button data-hold="right">&gt;</button></div>
    <div><button data-do="pause">II</button><button data-hold="jump">SPRUNG</button></div>
  </div>
  <div class="help">A / D laufen · Leertaste springen (lang drücken = höher) · ESC Pause</div>
</div>
"""

JS = """
const T = 12, GRAV = 1100, JUMP = -345, RUN = 112, BOUNCE = -485, MAXFALL = 430
const COYOTE = 0.1, BUFFER = 0.13, MOVE = 5 * T
const THEMES = {
  wiese:  { sky: ["#5fb4ff", "#7cc4ff", "#9fd6ff", "#c4e8ff"], ground: "#8a5a2b", top: "#3ec45a", dark: "#6b4420",
            plat: "#b97a3f", deadly: "#2f7fc1", far: "#7fc98a", near: "#4fae63" },
  hoehle: { sky: ["#140a22", "#1f1033", "#2b1645", "#361c55"], ground: "#4b3a63", top: "#7a64a0", dark: "#2f2342",
            plat: "#8a7aa8", deadly: "#ff6a1f", far: "#2a1a40", near: "#3a2756" },
  himmel: { sky: ["#3a1f7a", "#8a3f9a", "#e2699a", "#ffb07a"], ground: "#e9d7ff", top: "#ffffff", dark: "#b9a3e0",
            plat: "#ffffff", deadly: "#3a1f7a", far: "#f5c0e0", near: "#ffd7ef" },
}
const store = window.pippopJump || (window.pippopJump = {})
const running = new WeakMap()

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

function fresh(data) {
  const s = { run: data.run, coins: [], gems: [], enemies: [], movers: [], checks: [], bounce: [], time: 0,
              deaths: 0, taken: 0, done: false, flash: 0, sparkle: [] }
  data.map.forEach((row, y) => [...row].forEach((ch, x) => {
    const cx = x * T + T / 2, bottom = (y + 1) * T
    if (ch === "o") s.coins.push({ x: cx, y: y * T + T / 2, taken: false })
    if (ch === "*") s.gems.push({ x: cx, y: y * T + T / 2, taken: false, id: s.gems.length })
    if (ch === "E") s.enemies.push({ x: cx, y: bottom, dir: -1, alive: true })
    if (ch === "M") s.movers.push({ x0: x * T, x: x * T, y: y * T, dir: 1, dx: 0 })
    if (ch === "C") s.checks.push({ x: cx, y: bottom, on: false })
    if (ch === "B") s.bounce.push({ x: x * T, y: y * T })
    if (ch === "S") s.start = { x: cx, y: bottom }
    if (ch === "F") s.goal = { x: cx, y: bottom }
  }))
  s.spawn = { ...s.start }
  s.hero = { x: s.start.x, y: s.start.y, vx: 0, vy: 0, ground: false, face: 1, coyote: 0, buffer: 0, on: null }
  return s
}

export default function (component) {
  const { data, parentElement, setTriggerValue } = component
  if (running.has(parentElement)) running.get(parentElement)()
  if (!store.s || store.s.run !== data.run) store.s = fresh(data)
  const s = store.s
  const map = data.map, ROWS = map.length, COLS = map[0].length, WORLD = COLS * T, H = ROWS * T
  const theme = THEMES[data.theme]
  const root = parentElement.querySelector(".jump")
  const canvas = root.querySelector("canvas")
  const pause = root.querySelector(".pause")
  const ctx = canvas.getContext("2d")
  const hero = data.frames.map((rows) => sprite(rows, data.colors))
  const held = { left: false, right: false, jump: false }
  let paused = false, last = 0, W = 320, wasJump = false

  const tile = (x, y) => (x < 0 || x >= COLS) ? "#" : (y < 0 || y >= ROWS) ? "." : map[y][x]
  const solid = (x, y) => tile(x, y) === "#"
  const rect = (x, y, w, h, color) => { ctx.fillStyle = color; ctx.fillRect(Math.round(x), Math.round(y), w, h) }
  const text = (value, x, y, size, color, align) => {
    ctx.font = size + 'px "VT323", monospace'
    ctx.textAlign = align || "center"
    ctx.fillStyle = "#000"
    ctx.fillText(value, Math.round(x) + 1, Math.round(y) + 1)
    ctx.fillStyle = color
    ctx.fillText(value, Math.round(x), Math.round(y))
  }

  const finish = () => {
    s.done = true
    release()
    const result = { level: data.level, time: Math.round(s.time * 10) / 10, deaths: s.deaths,
                     coins: s.coins.filter((c) => c.taken).length, gems: s.gems.filter((g) => g.taken).map((g) => g.id) }
    setTriggerValue("done", JSON.stringify(result))
  }

  const die = () => {
    s.deaths += 1
    s.flash = 0.35
    const h = s.hero
    Object.assign(h, { x: s.spawn.x, y: s.spawn.y, vx: 0, vy: 0, ground: false, on: null, coyote: 0, buffer: 0 })
  }

  const act = (what) => {
    if (what === "pause" || what === "resume") {
      paused = what === "pause" ? !paused : false
      pause.classList.toggle("open", paused)
    } else if (what === "restart") {
      store.s = null
      Object.assign(s, fresh(data))
      paused = false
      pause.classList.remove("open")
    } else if (what === "quit") {
      release()
      setTriggerValue("quit", Date.now())
    }
  }

  const KEYS = { KeyA: "left", ArrowLeft: "left", KeyD: "right", ArrowRight: "right",
                 Space: "jump", KeyW: "jump", ArrowUp: "jump" }
  const onKey = (event) => {
    if (event.ctrlKey || event.metaKey || event.altKey) return
    if (event.composedPath().some((el) => el.tagName === "INPUT" || el.tagName === "TEXTAREA")) return
    const down = event.type === "keydown"
    const key = KEYS[event.code]
    if (key) held[key] = down
    else if (event.code === "Escape" && down) act("pause")
    else if (event.code !== "KeyC" && event.code !== "KeyR") return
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

  const overlap = (a, b) => a.l < b.r && a.r > b.l && a.t < b.b && a.b > b.t
  const box = (h) => ({ l: h.x - 4, r: h.x + 4, t: h.y - 16, b: h.y })

  // --- ein kleiner Schritt der Physik (1/120 Sekunde) ---
  const step = (dt) => {
    const h = s.hero
    s.time += dt
    for (const m of s.movers) {
      const before = m.x
      m.x += m.dir * 42 * dt
      if (m.x > m.x0 + MOVE) { m.x = m.x0 + MOVE; m.dir = -1 }
      if (m.x < m.x0) { m.x = m.x0; m.dir = 1 }
      m.dx = m.x - before
    }
    if (h.on) h.x += h.on.dx
    const dir = (held.right ? 1 : 0) - (held.left ? 1 : 0)
    const accel = h.ground ? 1600 : 1000
    const target = dir * RUN
    if (h.vx < target) h.vx = Math.min(target, h.vx + accel * dt)
    if (h.vx > target) h.vx = Math.max(target, h.vx - accel * dt)
    if (dir) h.face = dir
    if (held.jump && !wasJump) h.buffer = BUFFER
    wasJump = held.jump
    h.coyote = h.ground ? COYOTE : h.coyote - dt
    h.buffer -= dt
    if (h.buffer > 0 && h.coyote > 0) { h.vy = JUMP; h.buffer = 0; h.coyote = 0; h.ground = false; h.on = null }
    if (!held.jump && h.vy < -160) h.vy = -160  // kurz drücken = kleiner Sprung
    h.vy = Math.min(MAXFALL, h.vy + GRAV * dt)

    // waagerecht bewegen und an Wänden stoppen
    h.x += h.vx * dt
    let b = box(h)
    for (let ty = Math.floor(b.t / T); ty <= Math.floor((b.b - 0.01) / T); ty++) {
      for (let tx = Math.floor(b.l / T); tx <= Math.floor((b.r - 0.01) / T); tx++) {
        if (!solid(tx, ty)) continue
        if (h.vx > 0 || (h.vx === 0 && h.x < tx * T + T / 2)) h.x = tx * T - 4
        else h.x = (tx + 1) * T + 4
        h.vx = 0
        b = box(h)
      }
    }
    // senkrecht bewegen: Boden, Plattformen, Decke
    const feet = h.y
    h.y += h.vy * dt
    h.ground = false
    h.on = null
    b = box(h)
    if (h.vy >= 0) {
      for (let tx = Math.floor(b.l / T); tx <= Math.floor((b.r - 0.01) / T); tx++) {
        const ty = Math.floor(h.y / T)
        const ch = tile(tx, ty)
        if ((ch === "#" || (ch === "=" && feet <= ty * T + 0.5)) && h.y > ty * T) {
          h.y = ty * T; h.vy = 0; h.ground = true
        }
      }
      for (const m of s.movers) {
        if (b.r > m.x && b.l < m.x + 3 * T && feet <= m.y + 0.5 && h.y >= m.y) {
          h.y = m.y; h.vy = 0; h.ground = true; h.on = m
        }
      }
    } else {
      for (let tx = Math.floor(b.l / T); tx <= Math.floor((b.r - 0.01) / T); tx++) {
        const ty = Math.floor((h.y - 16) / T)
        if (solid(tx, ty)) { h.y = (ty + 1) * T + 16; h.vy = 0 }
      }
    }
    b = box(h)

    // Gefahren
    if (h.y > H + 24) return die()
    for (let ty = Math.floor(b.t / T); ty <= Math.floor((b.b - 0.01) / T); ty++) {
      for (let tx = Math.floor(b.l / T); tx <= Math.floor((b.r - 0.01) / T); tx++) {
        const ch = tile(tx, ty)
        if (ch === "^" && b.b > ty * T + 5) return die()
        if (ch === "~" && b.b > ty * T + 4) return die()
      }
    }
    for (const p of s.bounce) {
      if (h.vy >= 0 && b.r > p.x + 1 && b.l < p.x + T - 1 && b.b >= p.y + 6 && b.b <= p.y + T + 1) {
        h.vy = BOUNCE; h.ground = false; h.coyote = 0; p.squash = 0.2
      }
    }
    for (const e of s.enemies) {
      if (!e.alive) continue
      const ahead = e.x + e.dir * 6
      const below = tile(Math.floor(ahead / T), Math.floor(e.y / T))
      if (solid(Math.floor(ahead / T), Math.floor((e.y - 4) / T)) || !(below === "#" || below === "=")) e.dir *= -1
      e.x += e.dir * 28 * dt
      const eb = { l: e.x - 5, r: e.x + 5, t: e.y - 10, b: e.y }
      if (!overlap(b, eb)) continue
      if (h.vy > 0 && feet <= eb.t + 5) { e.alive = false; h.vy = -270; s.sparkle.push({ x: e.x, y: e.y - 5, t: 0.4 }) }
      else return die()
    }
    for (const c of s.coins) {
      if (!c.taken && Math.abs(c.x - h.x) < 8 && c.y > b.t - 4 && c.y < b.b + 4) {
        c.taken = true; s.sparkle.push({ x: c.x, y: c.y, t: 0.3 })
      }
    }
    for (const g of s.gems) {
      if (!g.taken && Math.abs(g.x - h.x) < 9 && g.y > b.t - 5 && g.y < b.b + 5) {
        g.taken = true; s.flash = -0.6
      }
    }
    for (const c of s.checks) {
      if (!c.on && Math.abs(c.x - h.x) < 8 && Math.abs(c.y - h.y) < 14) {
        s.checks.forEach((o) => { o.on = false })
        c.on = true; s.spawn = { x: c.x, y: c.y }
      }
    }
    if (Math.abs(s.goal.x - h.x) < 8 && Math.abs(s.goal.y - h.y) < 20) finish()
  }

  // --- Zeichnen ---
  const drawBackground = (cam) => {
    theme.sky.forEach((color, i) => rect(0, i * H / 4, W, H / 4 + 1, color))
    const t = s.time
    if (data.theme === "wiese") {
      rect(W - 50, 18, 16, 16, "#ffe45f")
      for (let i = 0; i < 5; i++) {
        const x = ((i * 150 - cam * 0.2 + t * 3) % (W + 160) + W + 160) % (W + 160) - 60
        rect(x, 22 + i * 9 % 30, 34, 7, "#fff"); rect(x + 8, 17 + i * 9 % 30, 16, 6, "#fff")
      }
    } else if (data.theme === "hoehle") {
      for (let i = 0; i < 26; i++) {
        const x = ((i * 53 - cam * 0.3) % (W + 40) + W + 40) % (W + 40) - 20, y = 30 + (i * 37) % 110
        const glow = 0.5 + 0.5 * Math.sin(t * 2 + i)
        rect(x, y, 2, 5, glow > 0.5 ? "#7df9ff" : "#4aa8c0"); rect(x - 1, y + 2, 4, 2, "#2f7f99")
      }
    } else {
      rect(W / 2 - 30 - cam * 0.05, 30, 60, 60, "#ffd27a")
      for (let i = 0; i < 6; i++) {
        const x = ((i * 120 - cam * 0.25 + t * 5) % (W + 140) + W + 140) % (W + 140) - 70
        rect(x, 100 + (i % 3) * 16, 60, 10, "#ffd7ef"); rect(x + 12, 92 + (i % 3) * 16, 30, 9, "#ffe6f4")
      }
    }
    for (const [speed, color, base] of [[0.2, theme.far, 60], [0.45, theme.near, 34]]) {
      for (let i = 0; i < 60; i++) {
        const x = i * 40 - cam * speed
        if (x < -40 || x > W) continue
        const h = base + (i * 29) % 30
        rect(x, H - h, 40, h, color)
      }
    }
  }

  const drawTiles = (cam) => {
    const first = Math.max(0, Math.floor(cam / T)), lastCol = Math.min(COLS - 1, first + Math.ceil(W / T) + 1)
    for (let y = 0; y < ROWS; y++) {
      for (let x = first; x <= lastCol; x++) {
        const ch = map[y][x], px = x * T - cam, py = y * T
        if (ch === "#" || ch === "%") {
          rect(px, py, T, T, theme.ground)
          rect(px + 2, py + 6, 2, 2, theme.dark); rect(px + 8, py + 9, 2, 2, theme.dark)
          if (tile(x, y - 1) !== "#" && tile(x, y - 1) !== "%") rect(px, py, T, 3, theme.top)
          if (ch === "%") rect(px + 5, py + 4, 1, 3, theme.dark)  // ein kleiner Riss verrät die falsche Wand
        } else if (ch === "=") {
          rect(px, py, T, 4, theme.plat); rect(px, py + 4, T, 1, theme.dark)
        } else if (ch === "^") {
          for (let i = 0; i < 3; i++) {
            rect(px + i * 4 + 1, py + 8, 3, 4, "#c9ced8"); rect(px + i * 4 + 2, py + 5, 1, 3, "#eef1f6")
          }
        } else if (ch === "~") {
          const wave = Math.floor(s.time * 4 + x) % 3
          rect(px, py + 3, T, T - 3, theme.deadly); rect(px + wave * 3, py + 3, 4, 1, "#fff8")
        } else if (ch === "C") {
          const c = s.checks.find((o) => Math.abs(o.x - (x * T + T / 2)) < 1 && Math.abs(o.y - (y + 1) * T) < 1)
          rect(px + 5, py - 10, 2, 22, "#ddd"); rect(px + 7, py - 10, 8, 6, c && c.on ? "#2ecc71" : "#e74c3c")
        } else if (ch === "F") {
          rect(px + 5, py - 30, 2, 42, "#ddd")
          for (let i = 0; i < 4; i++) for (let j = 0; j < 3; j++) rect(px + 7 + i * 3, py - 30 + j * 3, 3, 3, (i + j) % 2 ? "#111" : "#fff")
          rect(px + 2, py - 36, 8, 6, "#ffd93b")
        }
      }
    }
    for (const p of s.bounce) {
      const squash = p.squash > 0 ? 2 : 0
      p.squash = (p.squash || 0) - 1 / 60
      const px = p.x - cam
      rect(px + 4, p.y + 8, 4, 4, "#f3e7d3")
      rect(px + 1, p.y + 3 + squash, 10, 5 - squash, "#e74c3c"); rect(px + 3, p.y + 4 + squash, 2, 2, "#fff"); rect(px + 7, p.y + 5 + squash, 2, 1, "#fff")
    }
    for (const m of s.movers) {
      rect(m.x - cam, m.y, 3 * T, 4, theme.plat); rect(m.x - cam, m.y + 4, 3 * T, 2, theme.dark)
    }
  }

  const drawThings = (cam) => {
    for (const c of s.coins) {
      if (c.taken) continue
      const w = Math.max(1, Math.round(4 * Math.abs(Math.cos(s.time * 4 + c.x))))
      rect(c.x - cam - w / 2, c.y - 4, w, 8, "#ffd93b"); rect(c.x - cam - w / 2, c.y - 4, 1, 8, "#fff3a0")
    }
    for (const g of s.gems) {
      if (g.taken) continue
      const bob = Math.sin(s.time * 3 + g.x) * 2
      rect(g.x - cam - 1, g.y - 6 + bob, 3, 12, "#7df9ff"); rect(g.x - cam - 4, g.y - 2 + bob, 9, 4, "#7df9ff")
      rect(g.x - cam, g.y - 3 + bob, 1, 3, "#fff")
      if (Math.floor(s.time * 3) % 2) rect(g.x - cam + 5, g.y - 7 + bob, 1, 1, "#fff")
    }
    for (const e of s.enemies) {
      if (!e.alive) continue
      const x = e.x - cam, wob = Math.floor(s.time * 6) % 2
      rect(x - 5, e.y - 8 + wob, 10, 8 - wob, "#8e44ad"); rect(x - 4, e.y - 10 + wob, 8, 2, "#a55fc2")
      rect(x + (e.dir > 0 ? 0 : -3), e.y - 7 + wob, 2, 2, "#fff"); rect(x + (e.dir > 0 ? 3 : 0), e.y - 7 + wob, 2, 2, "#fff")
      rect(x - 5, e.y - 1, 3, 1, "#3b1650"); rect(x + 2, e.y - 1, 3, 1, "#3b1650")
    }
    s.sparkle = s.sparkle.filter((p) => (p.t -= 1 / 60) > 0)
    for (const p of s.sparkle) {
      const r = (0.4 - p.t) * 30
      for (let i = 0; i < 6; i++) rect(p.x - cam + Math.cos(i) * r, p.y + Math.sin(i) * r, 2, 2, "#fff6b0")
    }
  }

  const draw = () => {
    const h = s.hero
    const cam = Math.round(Math.max(0, Math.min(WORLD - W, h.x - W * 0.4)))
    drawBackground(cam)
    drawTiles(cam)
    drawThings(cam)
    const frame = !h.ground ? 1 : Math.abs(h.vx) > 5 ? [1, 0, 2, 0][Math.floor(s.time * 10) % 4] : 0
    const image = hero[frame]
    ctx.save()
    ctx.translate(Math.round(h.x - cam), Math.round(h.y - image.height))
    ctx.scale(h.face, 1)
    ctx.drawImage(image, -image.width / 2, 0)
    ctx.restore()
    if (s.flash > 0) { ctx.fillStyle = "rgba(255,40,60," + s.flash + ")"; ctx.fillRect(0, 0, W, H); s.flash -= 1 / 60 }
    if (s.flash < 0) { ctx.fillStyle = "rgba(125,249,255," + (-s.flash * 0.5) + ")"; ctx.fillRect(0, 0, W, H); s.flash += 1 / 60 }
    rect(0, 0, W, 14, "rgba(0,0,0,.45)")
    const coins = s.coins.filter((c) => c.taken).length
    text(data.name.toUpperCase(), 4, 11, 12, "#fff", "left")
    text("MÜNZEN " + coins + "/" + s.coins.length + "   KRISTALLE " + s.gems.filter((g) => g.taken).length + "/" + s.gems.length,
         W / 2, 11, 12, "#ffd93b")
    text(s.time.toFixed(1) + " s   FEHLER " + s.deaths, W - 4, 11, 12, "#fff", "right")
    if (s.done) {
      rect(0, H / 2 - 22, W, 34, "rgba(0,0,0,.6)")
      text("GESCHAFFT!", W / 2, H / 2, 26, "#ffd93b")
    } else if (s.time < 2.5) {
      text(data.hint, W / 2, 34, 12, "#fff")
    }
  }

  let request
  const loop = (now) => {
    const rectBox = canvas.getBoundingClientRect()
    if (rectBox.height) {
      W = Math.round(rectBox.width / rectBox.height * H)
      if (canvas.width !== W * 3) { canvas.width = W * 3; canvas.height = H * 3 }
      ctx.setTransform(3, 0, 0, 3, 0, 0)
      ctx.imageSmoothingEnabled = false
    }
    let dt = Math.min(0.05, (now - (last || now)) / 1000)
    last = now
    if (!paused && !s.done) {
      while (dt > 0) { const part = Math.min(dt, 1 / 120); step(part); dt -= part }
    }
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

_JUMP = st.components.v2.component("pippop_jump", html=HTML, css=CSS, js=JS)


def play(level, run, look, on_done, on_quit):
    """Startet ein Level. run: eine neue Zahl beginnt das Level von vorn."""
    frames, colors = avatar.frames(look)
    info = LEVELS[level]
    _JUMP(key="jump", on_done_change=on_done, on_quit_change=on_quit,
          data={"level": level, "run": run, "name": info["name"], "theme": info["theme"], "hint": info["hint"],
                "map": info["map"], "frames": frames, "colors": colors})


def result():
    """Das Ergebnis des gerade geschafften Levels als Wörterbuch."""
    value = st.session_state.get("jump")
    raw = value.get("done") if isinstance(value, dict) else getattr(value, "done", None)
    return json.loads(raw) if raw else None
