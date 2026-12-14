import * as React from "react"
import { ArrowRight, ArrowUpRight, Code2, Menu, Moon, Sun, X } from "lucide-react"
import {
  PALETTES,
  PALETTE_ORDER,
  REPO_LINKS,
  TECH_STACK,
  VERIFIED_STATS,
  type PaletteName,
  type PosterPalette,
} from "../data/projectData"
import { Asterisk, BubbleCanvas, LogoMark, formatStat, useInView } from "./BubbleCanvas"

const DISPLAY_FONT = '"Poppins", "Poppins Fallback", ui-sans-serif, system-ui, -apple-system, "Segoe UI", Roboto, sans-serif'

const NAV_ITEMS = [
  { id: "mission", label: "Brief" },
  { id: "demo", label: "Demo" },
  { id: "architecture", label: "Architecture" },
  { id: "gallery", label: "Gallery" },
  { id: "telemetry", label: "Telemetry" },
  { id: "deploy", label: "Deploy" },
] as const

function CountUpStat({
  value,
  label,
  meta,
  href,
  active,
  reduced,
}: {
  value: string
  label: string
  meta: string
  href: string
  active: boolean
  reduced: boolean
}) {
  const [shown, setShown] = React.useState(value)
  const animated = React.useRef(false)

  React.useEffect(() => {
    if (!active || animated.current) return
    animated.current = true
    if (reduced) {
      setShown(value)
      return
    }
    let raf = 0
    const start = performance.now()
    const dur = 850
    const tick = (now: number) => {
      const t = Math.min(1, (now - start) / dur)
      setShown(formatStat(value, 0.2 + 0.8 * t))
      if (t < 1) raf = requestAnimationFrame(tick)
    }
    raf = requestAnimationFrame(tick)
    return () => cancelAnimationFrame(raf)
  }, [active, reduced, value])

  return (
    <li className="aa-stat">
      <a href={href} target="_blank" rel="noreferrer" className="aa-stat-link">
        <div className="aa-stat-val">
          <span>{shown}</span>
          <ArrowUpRight size={16} className="aa-stat-ext" aria-hidden="true" />
        </div>
        <div className="aa-stat-desc">
          <strong>{label}</strong>
          <div className="aa-mono" style={{ color: "var(--aa-muted)", marginTop: 4 }}>
            {meta}
          </div>
        </div>
      </a>
    </li>
  )
}

export function PosterHeader({
  palette,
  onSelectPalette,
  theme,
  onToggleTheme,
  reduced,
}: {
  palette: PaletteName
  onSelectPalette: (p: PaletteName) => void
  theme: "light" | "dark"
  onToggleTheme: () => void
  reduced: boolean
}) {
  const [activeSection, setActiveSection] = React.useState<string>("mission")
  const [mobileOpen, setMobileOpen] = React.useState(false)

  React.useEffect(() => {
    const ids = NAV_ITEMS.map((item) => item.id)
    const elements = ids
      .map((id) => document.getElementById(id))
      .filter((el): el is HTMLElement => el !== null)
    if (!elements.length || typeof IntersectionObserver !== "function") return

    const io = new IntersectionObserver(
      (entries) => {
        const visible = entries
          .filter((entry) => entry.isIntersecting)
          .sort((a, b) => b.intersectionRatio - a.intersectionRatio)
        if (visible[0]?.target.id) {
          setActiveSection(visible[0].target.id)
        }
      },
      { rootMargin: "-22% 0px -58% 0px", threshold: [0.05, 0.25, 0.5] },
    )
    elements.forEach((el) => io.observe(el))
    return () => io.disconnect()
  }, [])

  React.useEffect(() => {
    if (!mobileOpen) return
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") setMobileOpen(false)
    }
    window.addEventListener("keydown", onKey)
    return () => window.removeEventListener("keydown", onKey)
  }, [mobileOpen])

  return (
    <header className="aa-nav-wrap">
      <div className="aa-in">
        <nav className="aa-nav" aria-label="Primary navigation">
          <a href="#top" className="aa-brand">
            <LogoMark size={30} reduced={reduced} title="AUTOCAR logo" />
            <span>AUTOCAR.</span>
            <span className="aa-issue-pill">#009</span>
          </a>

          <div className="aa-nav-links">
            {NAV_ITEMS.map((item) => (
              <a
                key={item.id}
                href={`#${item.id}`}
                data-active={activeSection === item.id}
              >
                {item.label}
              </a>
            ))}
          </div>

          <div className="aa-nav-controls">
            <div className="aa-swatches aa-hide-mobile" role="group" aria-label="Color palette">
              {PALETTE_ORDER.map((id) => {
                const p = PALETTES[id]
                return (
                  <button
                    key={id}
                    type="button"
                    className="aa-swatch"
                    data-active={palette === id}
                    onClick={() => onSelectPalette(id)}
                    aria-label={`${p.name} palette`}
                    title={p.name}
                    style={{
                      background: `linear-gradient(135deg, ${p.colors[0]}, ${p.colors[5] ?? p.accent})`,
                    }}
                  />
                )
              })}
            </div>

            <button
              type="button"
              className="aa-icon-btn"
              onClick={onToggleTheme}
              aria-label={theme === "dark" ? "Switch to light mode" : "Switch to dark mode"}
              title={theme === "dark" ? "Light mode" : "Dark mode"}
            >
              {theme === "dark" ? <Sun size={16} /> : <Moon size={16} />}
            </button>

            <a
              href={REPO_LINKS.gitlab}
              target="_blank"
              rel="noreferrer"
              className="aa-btn aa-btn-line aa-btn-sm aa-hide-mobile"
            >
              <Code2 size={14} />
              Source
            </a>

            <a href="#demo" className="aa-btn aa-btn-solid aa-btn-sm aa-hide-xs">
              Watch Demo
              <ArrowRight size={14} className="aa-arr" />
            </a>

            <button
              type="button"
              className="aa-icon-btn aa-mobile-toggle"
              onClick={() => setMobileOpen((open) => !open)}
              aria-expanded={mobileOpen}
              aria-controls="mobile-nav-drawer"
              aria-label={mobileOpen ? "Close navigation menu" : "Open navigation menu"}
            >
              {mobileOpen ? <X size={17} /> : <Menu size={17} />}
            </button>
          </div>
        </nav>

        {mobileOpen && (
          <div id="mobile-nav-drawer" className="aa-mobile-drawer">
            <div className="aa-mobile-links">
              {NAV_ITEMS.map((item) => (
                <a
                  key={item.id}
                  href={`#${item.id}`}
                  data-active={activeSection === item.id}
                  onClick={() => setMobileOpen(false)}
                >
                  {item.label}
                </a>
              ))}
            </div>
            <div className="aa-mobile-meta">
              <div className="aa-swatches" role="group" aria-label="Color palette">
                {PALETTE_ORDER.map((id) => {
                  const p = PALETTES[id]
                  return (
                    <button
                      key={id}
                      type="button"
                      className="aa-swatch"
                      data-active={palette === id}
                      onClick={() => onSelectPalette(id)}
                      aria-label={`${p.name} palette`}
                      style={{
                        background: `linear-gradient(135deg, ${p.colors[0]}, ${p.colors[5] ?? p.accent})`,
                      }}
                    />
                  )
                })}
              </div>
              <a
                href={REPO_LINKS.gitlab}
                target="_blank"
                rel="noreferrer"
                className="aa-btn aa-btn-solid aa-btn-sm"
                onClick={() => setMobileOpen(false)}
              >
                <Code2 size={14} />
                View Source
                <ArrowUpRight size={14} />
              </a>
            </div>
          </div>
        )}
      </div>
    </header>
  )
}

export function PosterHero({
  pal,
  reduced,
  onOpenHeroPhoto,
}: {
  pal: PosterPalette
  reduced: boolean
  onOpenHeroPhoto: () => void
}) {
  const [pops, setPops] = React.useState(0)
  const [wide, setWide] = React.useState(() => (typeof window !== "undefined" ? window.innerWidth >= 660 : true))
  const shellRef = React.useRef<HTMLDivElement | null>(null)
  const [statsRef, statsInView] = useInView(0.2)

  React.useEffect(() => {
    const el = shellRef.current
    if (!el) return
    const check = () => setWide(el.clientWidth >= 660)
    check()
    if (typeof ResizeObserver !== "function") return
    const ro = new ResizeObserver(check)
    ro.observe(el)
    return () => ro.disconnect()
  }, [])

  const wordMask = React.useMemo(
    () => ({
      kind: "text" as const,
      text: "Drive",
      font: DISPLAY_FONT,
      fit: wide ? 0.8 : 1.02,
      x: wide ? -0.02 : -0.03,
      baseline: 0.83,
    }),
    [wide],
  )

  const bandMask = React.useMemo(
    () => ({ kind: "logo" as const, cx: 0.84, cy: 0.5, size: 1.05, bar: true }),
    [],
  )

  return (
    <div ref={shellRef} id="top">
      <section className="aa-hero aa-sec">
        {/* Orbiting geometric arcs (cqi top offsets prevent height-driven CLS) */}
        <div className="aa-orbits" aria-hidden="true">
          <svg style={{ left: "38%", top: "-16cqi", width: "86cqi", height: "86cqi" }} viewBox="0 0 100 100" fill="none">
            <g className="aa-orbit-spin">
              <circle cx="50" cy="50" r="49" stroke="currentColor" strokeWidth=".16" />
              <circle cx="99" cy="50" r=".95" fill="var(--aa-blue)" />
            </g>
          </svg>
          <svg style={{ left: "-22%", top: "16cqi", width: "58cqi", height: "58cqi" }} viewBox="0 0 100 100" fill="none">
            <g className="aa-orbit-spin aa-orbit-spin-r">
              <circle cx="50" cy="50" r="49" stroke="currentColor" strokeWidth=".2" />
              <circle cx="50" cy="1" r="1.4" fill={pal.colors[6]} />
              {Array.from({ length: 14 }).map((_, i) => {
                const a = Math.PI * 0.62 + i * 0.075
                return (
                  <circle
                    key={i}
                    cx={50 + Math.cos(a) * 44}
                    cy={50 + Math.sin(a) * 44}
                    r={0.35 + (14 - i) * 0.06}
                    fill={pal.colors[(i % (pal.colors.length - 1)) + 1]}
                    opacity={0.4 + (14 - i) / 28}
                  />
                )
              })}
            </g>
          </svg>
        </div>

        <h1 className="aa-sr">AUTOCAR — Autonomous Robot Driving Engineering Case Study for IROC Vienna 2026/27</h1>

        {/* Giant interactive bubble-filled wordmark */}
        <div className="aa-wm">
          <BubbleCanvas
            seed={909}
            colors={pal.colors}
            density={2}
            scale={0.4}
            mask={wordMask}
            reduced={reduced}
            onPop={() => setPops((p) => p + 1)}
          />
          <div className="aa-hero-mark">
            <LogoMark size={132} follow reduced={reduced} title="AUTOCAR interactive compass" />
            {wide && (
              <div className="aa-title aa-hero-title">
                <span>AUTOCAR.</span>
                <span>IROC VIENNA</span>
              </div>
            )}
          </div>
        </div>

        <div className="aa-in">
          <div className="aa-hero-row">
            <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
              <span className="aa-issue-big">#009</span>
              {!wide && (
                <div className="aa-title aa-hero-title">
                  <span>AUTOCAR.</span>
                  <span>IROC VIENNA</span>
                </div>
              )}
              <div className="aa-role-kicker aa-mono">
                END-TO-END ROBOTICS · COMPUTER VISION · EMBEDDED · CAD
              </div>
              <span className="aa-hint aa-mono" aria-live="polite">
                <i className="aa-pop-dot" />
                Interactive canvas — click bubbles to pop
                {pops > 0 && <b>{pops} popped</b>}
              </span>
            </div>

            <div className="aa-hero-copy">
              <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
                <Asterisk size={20} />
                <span className="aa-label">Engineering Case Study · 332 FPS Local Autonomy</span>
              </div>
              <p>
                A 4WD differential-drive autonomous vehicle engineered for the{" "}
                <strong>28th International Robot Olympiad (Vienna 2026/27)</strong> — pairing a validated
                two-tier PETG chassis (<code>v009</code>), Raspberry Pi 5, IMX219-120 wide-angle vision, and a
                deterministic OpenCV behavior tree tested across <strong>31 unit</strong> and{" "}
                <strong>35 CAD checks</strong>.
              </p>

              <ul className="aa-stack-pills" aria-label="Core technology stack">
                {TECH_STACK.map((item) => (
                  <li key={item} className="aa-stack-pill aa-mono">
                    {item}
                  </li>
                ))}
              </ul>

              <div className="aa-ctas">
                <a href="#demo" className="aa-btn aa-btn-solid">
                  Watch Ultimate Demo
                  <ArrowRight size={14} className="aa-arr" />
                </a>
                <a href={REPO_LINKS.gitlab} target="_blank" rel="noreferrer" className="aa-btn aa-btn-line">
                  <Code2 size={14} />
                  View Source
                  <ArrowUpRight size={14} />
                </a>
                <a href="#architecture" className="aa-btn aa-btn-ghost">
                  Architecture →
                </a>
              </div>
              <div className="aa-credit">
                <span>149 × 176 × 116.7 MM · 7.47 MM MAX OFFSET</span>
                <span>PI 5 · LGPIO 10 KHZ · 50% CAP</span>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Full-width logo-cut bubble band */}
      <div className="aa-band" id="mission">
        <BubbleCanvas seed={2026} colors={pal.colors} density={1.35} scale={0.55} mask={bandMask} reduced={reduced} />
        <div className="aa-in">
          <div className="aa-band-title">
            AUTONOMOUS
            <br />
            VISION &amp; DRIVE.
          </div>
        </div>
      </div>

      {/* Mission Overview + Verified Count-Up Stats */}
      <section className="aa-sec aa-pad">
        <div className="aa-in">
          <div className="aa-meta aa-mono">
            <span>01 / MISSION BRIEF</span>
            <span>IROC VIENNA · JAN 12–16, 2027</span>
            <span>LOCAL PYTHON + OPENCV · ZERO CLOUD</span>
          </div>

          <div className="aa-mission-grid">
            <div>
              <h2 className="aa-h2">Pixels in. Differential PWM out.</h2>
              <p className="aa-lede">
                Perception sees only rectified 320×240 camera pixels and proximity — zero leaked arena pose.
                An asymmetric ROI splits elevated traffic signals and low blockbars from a near-field
                bird-view homography that drives a deterministic priority behavior tree at over 300 FPS.
              </p>

              <figure className="aa-hero-photo-frame">
                <img
                  src="./media/photos/hero-3q-front.webp"
                  width={1280}
                  height={720}
                  loading="lazy"
                  decoding="async"
                  alt="Assembled v009 Autonomous Driving Car on workbench"
                  onClick={onOpenHeroPhoto}
                />
                <figcaption className="aa-hero-photo-cap aa-mono">
                  <span>FIG 01 · ASSEMBLED CHASSIS v009 (PETG + PI 5 + IMX219-120)</span>
                  <button type="button" className="aa-label" onClick={onOpenHeroPhoto}>
                    Inspect Full-Res →
                  </button>
                </figcaption>
              </figure>
            </div>

            <div ref={statsRef}>
              <div className="aa-label" style={{ marginBottom: 14 }}>
                Verified Repository Evidence (Click to Audit Raw Artifacts)
              </div>
              <ul className="aa-stats">
                {VERIFIED_STATS.map((s) => (
                  <CountUpStat
                    key={s.label}
                    value={s.value}
                    label={s.label}
                    meta={s.meta}
                    href={s.href}
                    active={statsInView}
                    reduced={reduced}
                  />
                ))}
              </ul>

              <div
                style={{
                  marginTop: 22,
                  padding: "16px 18px",
                  borderRadius: 14,
                  border: "1px solid var(--aa-line-strong)",
                  background: "var(--aa-card)",
                  fontSize: 13.5,
                  color: "var(--aa-soft)",
                }}
              >
                <div className="aa-label" style={{ marginBottom: 6 }}>
                  Priority Behavior Stack
                </div>
                <strong>1. Emergency Stop</strong> (red light latch / &lt;20 cm LEGO pedestrian) →{" "}
                <strong>2. Barrier Wait</strong> → <strong>3. Missing Lane Hold</strong> (15–20 cm gap) →{" "}
                <strong>4. PID Lane Follower</strong> (50% 3S duty ceiling).
              </div>
            </div>
          </div>
        </div>
      </section>
    </div>
  )
}
