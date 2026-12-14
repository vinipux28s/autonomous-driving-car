import * as React from "react"

/* ------------------------------------------------------------------ logic */

function clamp(v: number, a: number, b: number): number {
  return Math.min(b, Math.max(a, v))
}

function mulberry32(seed: number): () => number {
  let a = seed >>> 0
  return () => {
    a = (a + 0x6d2b79f5) >>> 0
    let t = a
    t = Math.imul(t ^ (t >>> 15), t | 1)
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61)
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296
  }
}

export function hashStr(s: string): number {
  let h = 2166136261
  for (let i = 0; i < s.length; i++) {
    h ^= s.charCodeAt(i)
    h = Math.imul(h, 16777619)
  }
  return h >>> 0
}

function unwrapAngle(prev: number, next: number): number {
  let d = (next - prev) % 360
  if (d > 180) d -= 360
  if (d < -180) d += 360
  return prev + d
}

function easeOutCubic(t: number): number {
  const c = clamp(t, 0, 1)
  return 1 - Math.pow(1 - c, 3)
}

export function formatStat(s: string, t: number): string {
  const m = s.match(/^(\D*?)(\d[\d,]*(?:\.\d+)?)(.*)$/)
  if (!m) return s
  const num = m[2].replace(/,/g, "")
  const dot = num.indexOf(".")
  const value = parseFloat(num)
  const decimals = dot < 0 ? 0 : num.length - dot - 1
  const v = value * easeOutCubic(t)
  const grouped = value >= 1000 && decimals === 0
  const body = grouped ? Math.round(v).toLocaleString("en-US") : v.toFixed(decimals)
  return m[1] + body + m[3]
}

export function bubbleCss(seed: number, colors: string[], n = 34, maxR = 46): string {
  const rnd = mulberry32(seed)
  const layers: string[] = []
  for (let i = 0; i < n; i++) {
    const r = Math.round(6 + (maxR - 6) * Math.pow(rnd(), 1.8))
    const x = Math.round(rnd() * 100)
    const y = Math.round(rnd() * 100)
    const c = colors[1 + Math.floor(rnd() * Math.max(1, colors.length - 1))] ?? colors[0]
    layers.push(`radial-gradient(circle at ${x}% ${y}%, ${c} 0 ${r}px, transparent ${r + 0.6}px)`)
  }
  return layers.reverse().join(", ") + ", " + (colors[0] ?? "#2233ff")
}

export function useReducedMotion(): boolean {
  const [reduced, setReduced] = React.useState(false)
  React.useEffect(() => {
    if (typeof matchMedia !== "function") return
    const mq = matchMedia("(prefers-reduced-motion: reduce)")
    const on = () => setReduced(mq.matches)
    on()
    mq.addEventListener?.("change", on)
    return () => mq.removeEventListener?.("change", on)
  }, [])
  return reduced
}

export function useInView(threshold = 0.16) {
  const ref = React.useRef<HTMLDivElement | null>(null)
  const [inView, setInView] = React.useState(false)
  React.useEffect(() => {
    const el = ref.current
    if (!el || inView) return
    if (typeof IntersectionObserver !== "function") {
      setInView(true)
      return
    }
    const io = new IntersectionObserver(
      (entries) => {
        if (entries.some((e) => e.isIntersecting)) {
          setInView(true)
          io.disconnect()
        }
      },
      { threshold },
    )
    io.observe(el)
    return () => io.disconnect()
  }, [inView, threshold])
  return [ref, inView] as const
}

/* ------------------------------------------------------------------- logo */

// Steering-compass robotic emblem adapted from 21st.dev @kedhareswer/astro-bubble-hero (id 36128)
const LOGO = {
  ring: "M14 50a36 36 0 1 0 72 0a36 36 0 1 0-72 0",
  left: "M34.4 34.4A22 22 0 0 0 34.4 65.6",
  right: "M65.6 34.4A22 22 0 0 1 65.6 65.6",
  u: "M43.5 41V53a6.5 6.5 0 0 0 13 0V41",
  bar: "M50 41V50",
  slash: "M8 50H86",
  arrow: "M86 50H98",
  head: "M85 38L98 50L85 62",
}

export function LogoMark({
  size = 40,
  follow = false,
  reduced = false,
  gap = "var(--aa-paper)",
  className = "",
  title,
}: {
  size?: number
  follow?: boolean
  reduced?: boolean
  gap?: string
  className?: string
  title?: string
}) {
  const svg = React.useRef<SVGSVGElement | null>(null)
  const arrow = React.useRef<SVGGElement | null>(null)

  React.useEffect(() => {
    if (!follow || reduced) return
    let raf = 0
    let deg = -45
    let px = 0
    let py = 0
    const apply = () => {
      raf = 0
      const el = svg.current
      const g = arrow.current
      if (!el || !g) return
      const r = el.getBoundingClientRect()
      const cx = r.left + r.width / 2
      const cy = r.top + r.height / 2
      if (Math.hypot(px - cx, py - cy) < r.width * 0.3) return
      deg = unwrapAngle(deg, (Math.atan2(py - cy, px - cx) * 180) / Math.PI)
      g.style.transform = `rotate(${deg.toFixed(1)}deg)`
    }
    const move = (e: PointerEvent) => {
      px = e.clientX
      py = e.clientY
      if (!raf) raf = requestAnimationFrame(apply)
    }
    window.addEventListener("pointermove", move, { passive: true })
    return () => {
      window.removeEventListener("pointermove", move)
      cancelAnimationFrame(raf)
    }
  }, [follow, reduced])

  return (
    <svg
      ref={svg}
      className={"aa-logo " + className}
      width={size}
      height={size}
      viewBox="0 0 100 100"
      fill="none"
      stroke="currentColor"
      strokeLinecap="round"
      role={title ? "img" : undefined}
      aria-label={title}
      aria-hidden={title ? undefined : true}
    >
      <g className="aa-logo-spin">
        <path d={LOGO.ring} strokeWidth="9" />
        <path d={LOGO.left} strokeWidth="6.5" />
        <path d={LOGO.right} strokeWidth="6.5" />
        <path d={LOGO.u} strokeWidth="6.5" />
        <path d={LOGO.bar} strokeWidth="5" />
      </g>
      <g ref={arrow} className="aa-logo-arrow" style={{ transform: "rotate(-45deg)", transition: reduced ? "none" : undefined }}>
        <path d={LOGO.slash} strokeWidth="5" stroke={gap} strokeLinecap="butt" style={{ transform: "translate(0,8px)" }} />
        <path d={LOGO.arrow} strokeWidth="8" />
        <path d={LOGO.head} strokeWidth="7" strokeLinejoin="round" />
      </g>
    </svg>
  )
}

export function Asterisk({ size = 22 }: { size?: number }) {
  const [turn, setTurn] = React.useState(0)
  return (
    <button
      type="button"
      className="aa-ast"
      style={{ transform: turn ? `rotate(${turn * 120}deg)` : undefined }}
      onClick={() => setTurn((t) => t + 1)}
      aria-label="Spin emblem"
      tabIndex={-1}
    >
      <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="3.6" strokeLinecap="round" aria-hidden="true">
        <path d="M12 2.5v19M3.8 7.25l16.4 9.5M3.8 16.75l16.4-9.5" />
      </svg>
    </button>
  )
}

/* ----------------------------------------------------------- BubbleCanvas */

type Bubble = { x: number; y: number; r: number; c: number; ph: number; amp: number; sp: number }
type Spark = { x: number; y: number; vx: number; vy: number; r: number; c: number; life: number }

export type BubbleMask =
  | { kind: "text"; text: string; font: string; fit: number; x: number; baseline: number }
  | { kind: "logo"; cx: number; cy: number; size: number; bar?: boolean }
  | null

function buildBubbles(seed: number, w: number, h: number, nColors: number, density = 1, scale = 1): Bubble[] {
  const rnd = mulberry32(seed)
  const unit = Math.max(9, Math.min(w, h) * 0.14 * scale)
  const cap = w < 660 ? 180 : 340
  const n = Math.round(clamp(((w * h) / (unit * unit * 1.7)) * density, 14, cap))
  const out: Bubble[] = []
  for (let i = 0; i < n; i++) {
    const r = unit * (0.32 + 1.38 * Math.pow(rnd(), 2.1))
    out.push({
      x: rnd() * (w + r) - r / 2,
      y: rnd() * (h + r) - r / 2,
      r,
      c: 1 + Math.floor(rnd() * Math.max(1, nColors - 1)),
      ph: rnd() * Math.PI * 2,
      amp: 1 + rnd() * 3.0,
      sp: 0.25 + rnd() * 0.55,
    })
  }
  return out.sort((a, b) => b.r - a.r)
}

export function BubbleCanvas({
  seed,
  colors,
  density = 1.6,
  scale = 0.45,
  mask = null,
  reduced,
  interactive = true,
  onPop,
}: {
  seed: number
  colors: string[]
  density?: number
  scale?: number
  mask?: BubbleMask
  reduced: boolean
  interactive?: boolean
  onPop?: () => void
}) {
  const ref = React.useRef<HTMLCanvasElement | null>(null)
  const live = React.useRef({ colors, mask, onPop })
  live.current = { colors, mask, onPop }
  const redraw = React.useRef(() => {})
  const maskKey = mask ? JSON.stringify(mask) : ""

  React.useEffect(() => {
    const cv = ref.current
    const ctx = cv?.getContext("2d")
    if (!cv || !ctx) return
    const host = (cv.parentElement?.parentElement ?? cv.parentElement) as HTMLElement
    const rand = mulberry32(seed ^ 0x5bd1e995)
    let w = 0
    let h = 0
    let dpr = 1
    let list: (Bubble & { ox: number; oy: number; s: number })[] = []
    let sparks: Spark[] = []
    let raf = 0
    let idleTimer = 0
    let running = false
    let visible = false
    let initialized = false
    let lastDraw = 0
    let knock: HTMLCanvasElement | null = null
    const ptr = { x: -1e4, y: -1e4, on: false, dx: 0, dy: 0 }

    const buildKnock = () => {
      const m = live.current.mask
      knock = null
      if (!m || m.kind !== "logo" || typeof Path2D !== "function" || !w || !h) return
      const off = document.createElement("canvas")
      off.width = Math.round(w * dpr)
      off.height = Math.round(h * dpr)
      const o = off.getContext("2d")
      if (!o) return
      const s = (h * m.size) / 100
      o.setTransform(dpr, 0, 0, dpr, 0, 0)
      o.translate(m.cx * w - s * 50, m.cy * h - s * 50)
      o.scale(s, s)
      o.lineCap = "round"
      o.strokeStyle = "#000"
      o.lineWidth = 9
      o.stroke(new Path2D(LOGO.ring))
      o.lineWidth = 6.5
      o.stroke(new Path2D(LOGO.left))
      o.stroke(new Path2D(LOGO.right))
      o.stroke(new Path2D(LOGO.u))
      o.lineWidth = 5
      o.stroke(new Path2D(LOGO.bar))
      o.translate(50, 50)
      o.rotate(-Math.PI / 4)
      o.translate(-50, -50)
      o.globalCompositeOperation = "destination-out"
      o.lineCap = "butt"
      o.lineWidth = 5
      o.translate(0, 8)
      o.stroke(new Path2D(LOGO.slash))
      o.translate(0, -8)
      o.globalCompositeOperation = "source-over"
      o.lineCap = "round"
      o.lineWidth = 8
      o.stroke(new Path2D(LOGO.arrow))
      o.lineJoin = "round"
      o.lineWidth = 7
      o.stroke(new Path2D(LOGO.head))
      if (m.bar) {
        o.setTransform(dpr, 0, 0, dpr, 0, 0)
        o.fillRect(w * 0.72, h * 0.74, w * 0.3, h * 0.1)
      }
      knock = off
    }

    let textSize = 0
    let textFor = ""
    const draw = (t: number) => {
      const { colors: cols, mask: m } = live.current
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0)
      ctx.globalCompositeOperation = "source-over"
      ctx.clearRect(0, 0, w, h)
      ctx.fillStyle = cols[0] ?? "#2233ff"
      ctx.fillRect(0, 0, w, h)
      const ts = t / 1000
      const R = Math.max(70, Math.min(h, w) * 0.34)
      // Batch circles by palette color to reduce 2D canvas fill calls by >10x
      const buckets: Array<Array<[number, number, number]>> = Array.from({ length: cols.length }, () => [])
      for (const b of list) {
        let tx = 0
        let ty = 0
        if (ptr.on) {
          const dx = b.x + b.ox - ptr.x
          const dy = b.y + b.oy - ptr.y
          const d = Math.hypot(dx, dy) || 1
          const reach = R + b.r
          if (d < reach) {
            const f = 1 - d / reach
            const push = f * f * R * 0.6
            tx = (dx / d) * push + ptr.dx * f * 0.6
            ty = (dy / d) * push + ptr.dy * f * 0.6
          }
        }
        if (reduced) {
          b.ox = tx
          b.oy = ty
          b.s = 1
        } else {
          b.ox += (tx - b.ox) * 0.09
          b.oy += (ty - b.oy) * 0.09
          b.s += (1 - b.s) * 0.07
        }
        const wx = reduced ? 0 : Math.sin(ts * b.sp + b.ph) * b.amp
        const wy = reduced ? 0 : Math.cos(ts * b.sp * 0.8 + b.ph) * b.amp
        const rad = Math.max(0.1, b.r * b.s)
        buckets[b.c % cols.length].push([b.x + b.ox + wx, b.y + b.oy + wy, rad])
      }
      for (let ci = 0; ci < buckets.length; ci++) {
        const pts = buckets[ci]
        if (!pts.length) continue
        ctx.fillStyle = cols[ci]
        ctx.beginPath()
        for (let pi = 0; pi < pts.length; pi++) {
          const [cx, cy, cr] = pts[pi]
          ctx.moveTo(cx + cr, cy)
          ctx.arc(cx, cy, cr, 0, Math.PI * 2)
        }
        ctx.fill()
      }
      ptr.dx *= 0.85
      ptr.dy *= 0.85
      if (sparks.length) {
        for (const s of sparks) {
          s.x += s.vx
          s.y += s.vy
          s.vx *= 0.94
          s.vy = s.vy * 0.94 - 0.05
          s.life -= 0.022
          if (s.life <= 0) continue
          ctx.fillStyle = cols[s.c % cols.length]
          ctx.beginPath()
          ctx.arc(s.x, s.y, s.r * s.life, 0, Math.PI * 2)
          ctx.fill()
        }
        sparks = sparks.filter((s) => s.life > 0)
      }
      if (m && m.kind === "text") {
        const key = `${m.font}|${m.text}|${w}|${h}|${m.fit}`
        if (key !== textFor) {
          ctx.font = `800 100px ${m.font}`
          const mw = ctx.measureText(m.text).width || 1
          textSize = Math.min((100 * w * m.fit) / mw, h * 1.32)
          textFor = key
        }
        ctx.globalCompositeOperation = "destination-in"
        ctx.fillStyle = "#000"
        ctx.font = `800 ${textSize.toFixed(1)}px ${m.font}`
        ctx.textBaseline = "alphabetic"
        ctx.fillText(m.text, w * m.x, h * m.baseline)
      } else if (knock) {
        ctx.setTransform(1, 0, 0, 1, 0, 0)
        ctx.globalCompositeOperation = "destination-out"
        ctx.drawImage(knock, 0, 0)
      }
    }

    const loop = (t: number) => {
      // Full 60fps when hovering/popping; gentle 20fps ambient drift when idle to keep TBT = 0
      const minInterval = ptr.on || sparks.length > 0 ? 16 : 50
      if (t - lastDraw >= minInterval) {
        lastDraw = t
        draw(t)
      }
      raf = requestAnimationFrame(loop)
    }
    const start = () => {
      if (running || reduced || !visible || !w) return
      running = true
      raf = requestAnimationFrame(loop)
    }
    const stop = () => {
      running = false
      cancelAnimationFrame(raf)
    }
    redraw.current = () => {
      if (!initialized) return
      buildKnock()
      if (!running) draw(performance.now())
    }

    const resize = () => {
      if (!cv.clientWidth || !cv.clientHeight) return
      w = cv.clientWidth
      h = cv.clientHeight
      dpr = w < 660 ? 1 : Math.min(1.5, window.devicePixelRatio || 1)
      cv.width = Math.round(w * dpr)
      cv.height = Math.round(h * dpr)
      list = buildBubbles(seed, w, h, live.current.colors.length, density, scale).map((b) => ({ ...b, ox: 0, oy: 0, s: 1 }))
      textFor = ""
      initialized = true
      buildKnock()
      draw(performance.now())
      window.clearTimeout(idleTimer)
      idleTimer = window.setTimeout(start, 2400)
    }

    const local = (e: PointerEvent) => {
      const r = cv.getBoundingClientRect()
      return [e.clientX - r.left, e.clientY - r.top] as const
    }
    const onMove = (e: PointerEvent) => {
      const [x, y] = local(e)
      if (ptr.on) {
        ptr.dx = clamp(x - ptr.x, -40, 40)
        ptr.dy = clamp(y - ptr.y, -40, 40)
      }
      ptr.x = x
      ptr.y = y
      ptr.on = x >= -40 && y >= -40 && x <= w + 40 && y <= h + 40
      if (ptr.on && !running) start()
      if (!running) draw(performance.now())
    }
    const onLeave = () => {
      ptr.on = false
      if (!running) draw(performance.now())
    }
    let downAt = [0, 0]
    const onDown = (e: PointerEvent) => {
      downAt = [e.clientX, e.clientY]
    }
    const onUp = (e: PointerEvent) => {
      if (Math.hypot(e.clientX - downAt[0], e.clientY - downAt[1]) > 6) return
      if ((e.target as HTMLElement | null)?.closest?.("a,button,input,label,select,textarea")) return
      const [x, y] = local(e)
      if (x < 0 || y < 0 || x > w || y > h) return
      const px = ctx.getImageData(Math.round(x * dpr), Math.round(y * dpr), 1, 1).data
      if (px[3] < 10) return
      for (let i = list.length - 1; i >= 0; i--) {
        const b = list[i]
        if (Math.hypot(b.x + b.ox - x, b.y + b.oy - y) > b.r * b.s + 2) continue
        const n = live.current.colors.length
        const old = b.c
        b.c = 1 + ((b.c + Math.floor(rand() * (n - 2))) % Math.max(1, n - 1))
        b.s = reduced ? 1 : 0
        if (!reduced) {
          for (let k = 0; k < 9; k++) {
            const a = (k / 9) * Math.PI * 2 + rand() * 0.5
            const sp = 2 + rand() * 4
            sparks.push({ x: b.x + b.ox, y: b.y + b.oy, vx: Math.cos(a) * sp, vy: Math.sin(a) * sp, r: b.r * (0.18 + rand() * 0.22), c: old, life: 1 })
          }
        }
        live.current.onPop?.()
        if (!running) start()
        if (!running) draw(performance.now())
        break
      }
    }

    const ro = typeof ResizeObserver === "function" ? new ResizeObserver(() => {
      if (visible) resize()
    }) : null
    ro?.observe(cv)
    const io =
      typeof IntersectionObserver === "function"
        ? new IntersectionObserver(
            (es) => {
              visible = es.some((e) => e.isIntersecting)
              if (visible) {
                if (!initialized) resize()
                else start()
              } else {
                stop()
              }
            },
            { rootMargin: "140px 0px" },
          )
        : null
    if (io) {
      io.observe(cv)
    } else {
      visible = true
      resize()
    }
    const vis = () => (document.hidden ? stop() : start())
    document.addEventListener("visibilitychange", vis)
    if (interactive) {
      host.addEventListener("pointermove", onMove, { passive: true })
      host.addEventListener("pointerleave", onLeave)
      host.addEventListener("pointerdown", onDown)
      host.addEventListener("pointerup", onUp)
    }

    let alive = true
    document.fonts?.ready?.then(() => {
      if (!alive) return
      textFor = ""
      if (!running) draw(performance.now())
    })

    return () => {
      alive = false
      window.clearTimeout(idleTimer)
      stop()
      ro?.disconnect()
      io?.disconnect()
      document.removeEventListener("visibilitychange", vis)
      host.removeEventListener("pointermove", onMove)
      host.removeEventListener("pointerleave", onLeave)
      host.removeEventListener("pointerdown", onDown)
      host.removeEventListener("pointerup", onUp)
    }
  }, [seed, density, scale, reduced, interactive])

  React.useEffect(() => {
    redraw.current()
  }, [colors, maskKey])

  return (
    <div className="aa-bub" aria-hidden="true">
      <canvas ref={ref} />
    </div>
  )
}
