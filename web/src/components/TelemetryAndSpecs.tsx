import * as React from "react"
import telemetryRaw from "../data/telemetry.json"
import { BOM_ROWS, GPIO_ROWS, IROC_COMPLIANCE } from "../data/projectData"

interface TelemetryPoint {
  t: number
  pwmL: number
  pwmR: number
  offsetMm: number
  stepMs: number
  behavior: string
  red: boolean
  ped: boolean
}

const TELEM = telemetryRaw as {
  summary: {
    duration_s: number
    distance_m: number
    all_wheels_inside: boolean
    max_center_offset_mm: number
    mean_step_ms: number
    p95_step_ms: number
    events: Record<string, { t: number }>
  }
  points: TelemetryPoint[]
}

type ChartMetric = "pwm" | "offset" | "latency"
type BlueprintKey = "wiring" | "envelope"
type SpecTab = "compliance" | "bom" | "gpio"

export function TelemetryAndSpecs() {
  const [metric, setMetric] = React.useState<ChartMetric>("pwm")
  const [hoverIdx, setHoverIdx] = React.useState<number>(Math.floor(TELEM.points.length * 0.4))
  const [blueprint, setBlueprint] = React.useState<BlueprintKey>("wiring")
  const [specTab, setSpecTab] = React.useState<SpecTab>("compliance")

  const points = TELEM.points
  const summary = TELEM.summary
  const events = summary.events
  const active = points[hoverIdx] ?? points[0]

  const W = 1040
  const H = 300
  const padL = 54
  const padR = 24
  const padT = 26
  const padB = 34
  const tMax = summary.duration_s || 33.8

  const xOf = (t: number) => padL + (t / tMax) * (W - padL - padR)
  const yOf = (val: number, minV: number, maxV: number) => {
    const clamped = Math.max(minV, Math.min(maxV, val))
    return H - padB - ((clamped - minV) / (maxV - minV)) * (H - padT - padB)
  }

  const spans = React.useMemo(() => {
    const list: { t0: number; t1: number; label: string; color: string }[] = []
    if (events.barrier_stop && events.barrier_open) {
      list.push({ t0: events.barrier_stop.t, t1: events.barrier_open.t, label: "BARRIER", color: "#f59e0b" })
    }
    if (events.gap_hold_start && events.gap_reacquired) {
      list.push({ t0: events.gap_hold_start.t, t1: events.gap_reacquired.t, label: "15cm GAP", color: "#a855f7" })
    }
    if (events.red_light_stop && events.green_light_go) {
      list.push({ t0: events.red_light_stop.t, t1: events.green_light_go.t, label: "RED LIGHT", color: "#ef4444" })
    }
    if (events.pedestrian_stop && events.pedestrian_clear) {
      list.push({ t0: events.pedestrian_stop.t, t1: events.pedestrian_clear.t, label: "LEGO STOP", color: "#38bdf8" })
    }
    return list
  }, [events])

  const pathFor = (fn: (p: TelemetryPoint) => number, minV: number, maxV: number) =>
    points.map((p, i) => `${i === 0 ? "M" : "L"}${xOf(p.t).toFixed(1)},${yOf(fn(p), minV, maxV).toFixed(1)}`).join(" ")

  const handlePointer = (e: React.PointerEvent<SVGSVGElement>) => {
    const rect = e.currentTarget.getBoundingClientRect()
    const relX = ((e.clientX - rect.left) / rect.width) * W
    const frac = Math.max(0, Math.min(1, (relX - padL) / (W - padL - padR)))
    const targetT = frac * tMax
    let best = 0
    let bestD = Infinity
    for (let i = 0; i < points.length; i++) {
      const d = Math.abs(points[i].t - targetT)
      if (d < bestD) {
        bestD = d
        best = i
      }
    }
    setHoverIdx(best)
  }

  const yConfig =
    metric === "pwm"
      ? { min: 0, max: 140, ticks: [0, 40, 80, 120], unit: "PWM" }
      : metric === "offset"
        ? { min: 0, max: 12, ticks: [0, 4, 8, 12], unit: "mm" }
        : { min: 0, max: 12, ticks: [0, 4, 8, 12], unit: "ms" }

  return (
    <section id="telemetry" className="aa-sec aa-pad" style={{ borderTop: "1px solid var(--aa-line)" }}>
      <div className="aa-in">
        <div className="aa-meta aa-mono">
          <span>04 / LIVE TELEMETRY &amp; ENGINEERING BLUEPRINTS</span>
          <span>REAL AUTOCAR FULL-MISSION RUN ({summary.duration_s.toFixed(1)}S · {summary.distance_m.toFixed(2)}M)</span>
          <span>SCRUB CHART TO INSPECT</span>
        </div>

        <h2 className="aa-h2">Deterministic control, measured.</h2>
        <p className="aa-lede">
          Every trace below comes directly from running <code>scripts/run_showcase_mission.py</code> through
          the real <code>autocar</code> vision &amp; behavior-tree stack — drag or hover across the timeline to
          inspect exact PWM, lane error, and frame latency at any tick.
        </p>

        {/* Interactive SVG Telemetry Explorer */}
        <div className="aa-panel">
          <div className="aa-telem-head">
            <div className="aa-tabs" role="tablist" aria-label="Telemetry metric">
              <button type="button" role="tab" aria-selected={metric === "pwm"} className="aa-tab" data-active={metric === "pwm"} onClick={() => setMetric("pwm")}>
                Differential PWM (L / R)
              </button>
              <button type="button" role="tab" aria-selected={metric === "offset"} className="aa-tab" data-active={metric === "offset"} onClick={() => setMetric("offset")}>
                Lane Offset (mm)
              </button>
              <button type="button" role="tab" aria-selected={metric === "latency"} className="aa-tab" data-active={metric === "latency"} onClick={() => setMetric("latency")}>
                Frame Latency (ms)
              </button>
            </div>

            <div className="aa-readout" aria-live="polite">
              <span>T+<strong>{active.t.toFixed(2)}s</strong></span>
              <span>STATE <strong>{active.behavior}</strong></span>
              <span>PWM <strong>L {active.pwmL} / R {active.pwmR}</strong></span>
              <span>OFFSET <strong>{active.offsetMm.toFixed(2)} mm</strong></span>
              <span>TICK <strong>{active.stepMs.toFixed(2)} ms</strong></span>
            </div>
          </div>

          <svg
            className="aa-chart-svg"
            viewBox={`0 0 ${W} ${H}`}
            onPointerMove={handlePointer}
            onPointerDown={handlePointer}
            role="img"
            aria-label="Interactive autocar full-mission telemetry graph"
          >
            {/* Grid & Y labels */}
            {yConfig.ticks.map((v) => {
              const y = yOf(v, yConfig.min, yConfig.max)
              return (
                <g key={v}>
                  <line x1={padL} y1={y} x2={W - padR} y2={y} stroke="rgba(148,163,184,0.18)" strokeWidth="1" />
                  <text x={padL - 10} y={y + 4} textAnchor="end" fill="#94a3b8" fontSize="11" fontFamily="JetBrains Mono, monospace">
                    {v}
                  </text>
                </g>
              )
            })}

            {/* Mission event shaded regions */}
            {spans.map((sp) => {
              const sx0 = xOf(sp.t0)
              const sx1 = Math.max(sx0 + 4, xOf(sp.t1))
              return (
                <g key={sp.label}>
                  <rect x={sx0} y={padT} width={sx1 - sx0} height={H - padT - padB} fill={sp.color} fillOpacity="0.16" />
                  <line x1={sx0} y1={padT} x2={sx0} y2={H - padB} stroke={sp.color} strokeWidth="1.5" />
                  <text x={sx0 + 6} y={padT + 14} fill={sp.color} fontSize="10.5" fontWeight="700" fontFamily="JetBrains Mono, monospace">
                    {sp.label}
                  </text>
                </g>
              )
            })}

            {/* Data curves */}
            {metric === "pwm" && (
              <>
                <path d={pathFor((p) => p.pwmL, 0, 140)} fill="none" stroke="#38bdf8" strokeWidth="2.6" />
                <path d={pathFor((p) => p.pwmR, 0, 140)} fill="none" stroke="#fbbf24" strokeWidth="2.6" />
              </>
            )}
            {metric === "offset" && (
              <>
                <line x1={padL} y1={yOf(10, 0, 12)} x2={W - padR} y2={yOf(10, 0, 12)} stroke="#64748b" strokeDasharray="5,4" strokeWidth="1" />
                <path d={pathFor((p) => p.offsetMm, 0, 12)} fill="none" stroke="#34d399" strokeWidth="2.8" />
              </>
            )}
            {metric === "latency" && (
              <path d={pathFor((p) => p.stepMs, 0, 12)} fill="none" stroke="#c084fc" strokeWidth="2.4" />
            )}

            {/* Hover crosshair */}
            <line x1={xOf(active.t)} y1={padT} x2={xOf(active.t)} y2={H - padB} stroke="#ffffff" strokeOpacity="0.7" strokeDasharray="4,3" strokeWidth="1.2" />
            {metric === "pwm" && (
              <>
                <circle cx={xOf(active.t)} cy={yOf(active.pwmL, 0, 140)} r="5" fill="#38bdf8" stroke="#06091c" strokeWidth="2" />
                <circle cx={xOf(active.t)} cy={yOf(active.pwmR, 0, 140)} r="5" fill="#fbbf24" stroke="#06091c" strokeWidth="2" />
              </>
            )}
            {metric === "offset" && (
              <circle cx={xOf(active.t)} cy={yOf(active.offsetMm, 0, 12)} r="5.5" fill="#34d399" stroke="#06091c" strokeWidth="2" />
            )}
            {metric === "latency" && (
              <circle cx={xOf(active.t)} cy={yOf(active.stepMs, 0, 12)} r="5.5" fill="#c084fc" stroke="#06091c" strokeWidth="2" />
            )}

            {/* X-axis ticks */}
            {[0, 5, 10, 15, 20, 25, 30].map((sec) => (
              <text key={sec} x={xOf(sec)} y={H - 10} textAnchor="middle" fill="#94a3b8" fontSize="11" fontFamily="JetBrains Mono, monospace">
                {sec}s
              </text>
            ))}
          </svg>
        </div>

        {/* Blueprints Panel */}
        <div className="aa-panel">
          <div className="aa-telem-head">
            <div>
              <div className="aa-label">Architecture Blueprints</div>
              <h3 style={{ fontWeight: 800, fontSize: 22, marginTop: 4 }}>
                {blueprint === "wiring" ? "Electrical & Single-Driver GPIO Architecture" : "IROC Vienna 2026/27 Envelope Compliance"}
              </h3>
            </div>
            <div className="aa-tabs">
              <button type="button" className="aa-tab" data-active={blueprint === "wiring"} onClick={() => setBlueprint("wiring")}>
                Wiring &amp; Pinout SVG
              </button>
              <button type="button" className="aa-tab" data-active={blueprint === "envelope"} onClick={() => setBlueprint("envelope")}>
                IROC Envelope SVG
              </button>
            </div>
          </div>
          <img
            src={blueprint === "wiring" ? "./media/diagrams/wiring-pinout.svg" : "./media/diagrams/iroc-envelope.svg"}
            alt={blueprint === "wiring" ? "Electrical Architecture and GPIO Pinout" : "IROC Mechanical Size Compliance"}
            style={{ width: "100%", height: "auto", borderRadius: 12, display: "block" }}
          />
        </div>

        {/* Compliance / BOM / GPIO Tabs */}
        <div className="aa-panel">
          <div className="aa-telem-head">
            <div className="aa-tabs" role="tablist" aria-label="Technical tables">
              <button type="button" role="tab" aria-selected={specTab === "compliance"} className="aa-tab" data-active={specTab === "compliance"} onClick={() => setSpecTab("compliance")}>
                IROC Compliance Matrix
              </button>
              <button type="button" role="tab" aria-selected={specTab === "bom"} className="aa-tab" data-active={specTab === "bom"} onClick={() => setSpecTab("bom")}>
                Complete Vehicle BOM
              </button>
              <button type="button" role="tab" aria-selected={specTab === "gpio"} className="aa-tab" data-active={specTab === "gpio"} onClick={() => setSpecTab("gpio")}>
                Raspberry Pi 5 GPIO Map
              </button>
            </div>
            <span className="aa-mono" style={{ color: "var(--aa-muted)" }}>
              REVISION practical-prototype-2 · v009 / v010
            </span>
          </div>

          <div className="aa-table-wrap">
            {specTab === "compliance" && (
              <table className="aa-table">
                <thead>
                  <tr>
                    <th>Clause</th>
                    <th>IROC Requirement</th>
                    <th>Implemented Solution</th>
                    <th>Status</th>
                  </tr>
                </thead>
                <tbody>
                  {IROC_COMPLIANCE.map((row) => (
                    <tr key={row.clause}>
                      <td className="aa-mono"><strong>{row.clause}</strong></td>
                      <td>{row.requirement}</td>
                      <td>{row.solution}</td>
                      <td><span className="aa-pass">{row.status}</span></td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}

            {specTab === "bom" && (
              <table className="aa-table">
                <thead>
                  <tr>
                    <th>Subsystem</th>
                    <th>Component</th>
                    <th>Qty</th>
                    <th>Engineering Spec</th>
                  </tr>
                </thead>
                <tbody>
                  {BOM_ROWS.map((row) => (
                    <tr key={row.part}>
                      <td className="aa-mono"><strong>{row.subsystem}</strong></td>
                      <td><strong>{row.part}</strong></td>
                      <td className="aa-mono">{row.qty}</td>
                      <td>{row.spec}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}

            {specTab === "gpio" && (
              <table className="aa-table">
                <thead>
                  <tr>
                    <th>Signal</th>
                    <th>BCM GPIO</th>
                    <th>Header Pin</th>
                    <th>Function</th>
                  </tr>
                </thead>
                <tbody>
                  {GPIO_ROWS.map((row) => (
                    <tr key={row.signal}>
                      <td className="aa-mono"><strong>{row.signal}</strong></td>
                      <td className="aa-mono">{row.bcm}</td>
                      <td className="aa-mono">{row.pin}</td>
                      <td>{row.role}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>
        </div>
      </div>
    </section>
  )
}
