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
  const H = 316
  const padL = 58
  const padR = 24
  const padT = 30
  const padB = 34
  const tMax = summary.duration_s || 33.8

  const xOf = (t: number) => padL + (t / tMax) * (W - padL - padR)
  const yOf = (val: number, minV: number, maxV: number) => {
    const clamped = Math.max(minV, Math.min(maxV, val))
    return H - padB - ((clamped - minV) / (maxV - minV)) * (H - padT - padB)
  }

  const spans = React.useMemo(() => {
    const list: { t0: number; t1: number; label: string; color: string; jumpT: number }[] = []
    if (events.barrier_stop && events.barrier_open) {
      list.push({
        t0: events.barrier_stop.t,
        t1: events.barrier_open.t,
        label: "BARRIER",
        color: "#f59e0b",
        jumpT: (events.barrier_stop.t + events.barrier_open.t) * 0.5,
      })
    }
    if (events.gap_hold_start && events.gap_reacquired) {
      list.push({
        t0: events.gap_hold_start.t,
        t1: events.gap_reacquired.t,
        label: "15cm GAP",
        color: "#a855f7",
        jumpT: (events.gap_hold_start.t + events.gap_reacquired.t) * 0.5,
      })
    }
    if (events.red_light_stop && events.green_light_go) {
      list.push({
        t0: events.red_light_stop.t,
        t1: events.green_light_go.t,
        label: "RED LIGHT",
        color: "#ef4444",
        jumpT: (events.red_light_stop.t + events.green_light_go.t) * 0.5,
      })
    }
    if (events.pedestrian_stop && events.pedestrian_clear) {
      list.push({
        t0: events.pedestrian_stop.t,
        t1: events.pedestrian_clear.t,
        label: "LEGO STOP",
        color: "#38bdf8",
        jumpT: (events.pedestrian_stop.t + events.pedestrian_clear.t) * 0.5,
      })
    }
    return list
  }, [events])

  const jumpToTime = (targetT: number) => {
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

  const pathFor = (fn: (p: TelemetryPoint) => number, minV: number, maxV: number) =>
    points.map((p, i) => `${i === 0 ? "M" : "L"}${xOf(p.t).toFixed(1)},${yOf(fn(p), minV, maxV).toFixed(1)}`).join(" ")

  const handlePointer = (e: React.PointerEvent<SVGSVGElement>) => {
    const rect = e.currentTarget.getBoundingClientRect()
    const relX = ((e.clientX - rect.left) / rect.width) * W
    const frac = Math.max(0, Math.min(1, (relX - padL) / (W - padL - padR)))
    jumpToTime(frac * tMax)
  }

  const yConfig =
    metric === "pwm"
      ? { min: 0, max: 145, ticks: [0, 40, 80, 127], unit: "PWM" }
      : metric === "offset"
        ? { min: 0, max: 12, ticks: [0, 4, 8, 12], unit: "MM" }
        : { min: 0, max: 18, ticks: [0, 4, 8, 12, 16.7], unit: "MS" }

  return (
    <section id="telemetry" className="aa-sec aa-pad" style={{ borderTop: "1px solid var(--aa-line)" }}>
      <div className="aa-in">
        <div className="aa-meta aa-mono">
          <span>05 / LIVE TELEMETRY &amp; ENGINEERING BLUEPRINTS</span>
          <span>REAL AUTOCAR FULL-MISSION RUN ({summary.duration_s.toFixed(1)}S · {summary.distance_m.toFixed(2)}M)</span>
          <span>SCRUB CHART OR JUMP TO EVENT</span>
        </div>

        <h2 className="aa-h2">Deterministic control, measured.</h2>
        <p className="aa-lede">
          Every trace below comes directly from running <code>scripts/run_showcase_mission.py</code> through
          the real <code>autocar</code> vision &amp; behavior-tree stack — scrub the timeline or click any
          mission marker to inspect exact PWM, lane error, and frame latency.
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

          {/* Chart legend + event quick-jump bar */}
          <div className="aa-chart-toolbar">
            <div className="aa-chart-legend aa-mono">
              {metric === "pwm" && (
                <>
                  <span><i style={{ background: "#38bdf8" }} /> Left PWM (Ch A)</span>
                  <span><i style={{ background: "#fbbf24" }} /> Right PWM (Ch B)</span>
                  <span><i style={{ background: "#64748b" }} /> 50% 3S Ceiling (127)</span>
                </>
              )}
              {metric === "offset" && (
                <>
                  <span><i style={{ background: "#34d399" }} /> Centerline Offset (Peak {summary.max_center_offset_mm.toFixed(2)} mm)</span>
                  <span><i style={{ background: "#64748b" }} /> 10 mm Tolerance Guide</span>
                </>
              )}
              {metric === "latency" && (
                <>
                  <span><i style={{ background: "#c084fc" }} /> Tick Time (Mean {summary.mean_step_ms.toFixed(2)} ms · p95 {summary.p95_step_ms.toFixed(2)} ms)</span>
                  <span><i style={{ background: "#ef4444" }} /> 16.7 ms 60 Hz Budget</span>
                </>
              )}
            </div>

            <div className="aa-event-jumps" role="group" aria-label="Jump to mission event">
              {spans.map((sp) => {
                const isHere = active.t >= sp.t0 - 0.15 && active.t <= sp.t1 + 0.15
                return (
                  <button
                    key={sp.label}
                    type="button"
                    className="aa-event-pill aa-mono"
                    data-active={isHere}
                    onClick={() => jumpToTime(sp.jumpT)}
                  >
                    <i style={{ background: sp.color }} />
                    {sp.label}
                  </button>
                )
              })}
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
            {/* Y-axis unit */}
            <text x={14} y={padT - 10} fill="#94a3b8" fontSize="10" fontWeight="700" fontFamily="JetBrains Mono, monospace">
              {yConfig.unit}
            </text>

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

            {/* Data curves & safety reference lines */}
            {metric === "pwm" && (
              <>
                <line x1={padL} y1={yOf(127, 0, 145)} x2={W - padR} y2={yOf(127, 0, 145)} stroke="#94a3b8" strokeDasharray="5,4" strokeWidth="1.1" />
                <text x={W - padR - 4} y={yOf(127, 0, 145) - 6} textAnchor="end" fill="#94a3b8" fontSize="10" fontFamily="JetBrains Mono, monospace">
                  50% DUTY CEILING (127)
                </text>
                <path d={pathFor((p) => p.pwmL, 0, 145)} fill="none" stroke="#38bdf8" strokeWidth="2.6" />
                <path d={pathFor((p) => p.pwmR, 0, 145)} fill="none" stroke="#fbbf24" strokeWidth="2.6" />
              </>
            )}
            {metric === "offset" && (
              <>
                <line x1={padL} y1={yOf(10, 0, 12)} x2={W - padR} y2={yOf(10, 0, 12)} stroke="#94a3b8" strokeDasharray="5,4" strokeWidth="1.1" />
                <text x={W - padR - 4} y={yOf(10, 0, 12) - 6} textAnchor="end" fill="#94a3b8" fontSize="10" fontFamily="JetBrains Mono, monospace">
                  10 MM GUIDE (PEAK 7.47 MM)
                </text>
                <path d={pathFor((p) => p.offsetMm, 0, 12)} fill="none" stroke="#34d399" strokeWidth="2.8" />
              </>
            )}
            {metric === "latency" && (
              <>
                <line x1={padL} y1={yOf(16.7, 0, 18)} x2={W - padR} y2={yOf(16.7, 0, 18)} stroke="#ef4444" strokeDasharray="5,4" strokeWidth="1.2" />
                <text x={W - padR - 4} y={yOf(16.7, 0, 18) - 6} textAnchor="end" fill="#fca5a5" fontSize="10" fontFamily="JetBrains Mono, monospace">
                  60 HZ FRAME BUDGET (16.7 MS)
                </text>
                <path d={pathFor((p) => p.stepMs, 0, 18)} fill="none" stroke="#c084fc" strokeWidth="2.4" />
              </>
            )}

            {/* Hover crosshair */}
            <line x1={xOf(active.t)} y1={padT} x2={xOf(active.t)} y2={H - padB} stroke="#ffffff" strokeOpacity="0.7" strokeDasharray="4,3" strokeWidth="1.2" />
            {metric === "pwm" && (
              <>
                <circle cx={xOf(active.t)} cy={yOf(active.pwmL, 0, 145)} r="5" fill="#38bdf8" stroke="#06091c" strokeWidth="2" />
                <circle cx={xOf(active.t)} cy={yOf(active.pwmR, 0, 145)} r="5" fill="#fbbf24" stroke="#06091c" strokeWidth="2" />
              </>
            )}
            {metric === "offset" && (
              <circle cx={xOf(active.t)} cy={yOf(active.offsetMm, 0, 12)} r="5.5" fill="#34d399" stroke="#06091c" strokeWidth="2" />
            )}
            {metric === "latency" && (
              <circle cx={xOf(active.t)} cy={yOf(active.stepMs, 0, 18)} r="5.5" fill="#c084fc" stroke="#06091c" strokeWidth="2" />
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
            width={blueprint === "wiring" ? 1200 : 1120}
            height={blueprint === "wiring" ? 660 : 460}
            loading="lazy"
            decoding="async"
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
