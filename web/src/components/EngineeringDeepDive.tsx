import * as React from "react"
import { ArrowUpRight, CheckCircle2, Cpu, FileCode2, ShieldCheck } from "lucide-react"
import { ARCHITECTURE_STAGES, ENGINEERING_DECISIONS } from "../data/projectData"

export function EngineeringDeepDive() {
  const [selectedStageId, setSelectedStageId] = React.useState(ARCHITECTURE_STAGES[0].id)

  const stage =
    ARCHITECTURE_STAGES.find((item) => item.id === selectedStageId) ?? ARCHITECTURE_STAGES[0]

  return (
    <section
      id="architecture"
      className="aa-sec aa-pad"
      style={{ borderTop: "1px solid var(--aa-line)" }}
    >
      <div className="aa-in">
        <div className="aa-meta aa-mono">
          <span>03 / ARCHITECTURE &amp; ENGINEERING DECISIONS</span>
          <span>6-STAGE DETERMINISTIC PIPELINE</span>
          <span>CLICK ANY STAGE TO INSPECT SOURCE</span>
        </div>

        <h2 className="aa-h2">How the system is engineered.</h2>
        <p className="aa-lede">
          Built as a testable, hardware-isolated stack: the same perception and priority behavior tree
          runs identically in desktop simulation and on Raspberry Pi 5 over CSI + <code>lgpio</code>.
          Select any stage below to inspect its contract, timing guarantee, and source module.
        </p>

        {/* Interactive 6-Stage Pipeline */}
        <div className="aa-panel">
          <div className="aa-pipeline-steps" role="tablist" aria-label="Autonomy pipeline stages">
            {ARCHITECTURE_STAGES.map((item) => {
              const active = item.id === stage.id
              return (
                <button
                  key={item.id}
                  type="button"
                  role="tab"
                  aria-selected={active}
                  className="aa-pipe-step"
                  data-active={active}
                  onClick={() => setSelectedStageId(item.id)}
                >
                  <span className="aa-pipe-num aa-mono">{item.step}</span>
                  <span className="aa-pipe-title">{item.title}</span>
                  <span className="aa-pipe-rate aa-mono">{item.rate}</span>
                </button>
              )
            })}
          </div>

          <div className="aa-pipe-detail" role="tabpanel">
            <div className="aa-pipe-detail-head">
              <div>
                <div className="aa-label">
                  Stage {stage.step} · {stage.rate}
                </div>
                <h3 className="aa-pipe-detail-title">{stage.title}</h3>
              </div>
              <a
                href={stage.href}
                target="_blank"
                rel="noreferrer"
                className="aa-btn aa-btn-line aa-btn-sm"
              >
                <FileCode2 size={14} />
                {stage.module}
                <ArrowUpRight size={14} />
              </a>
            </div>

            <p className="aa-pipe-summary">{stage.summary}</p>

            <div className="aa-pipe-specs">
              <div className="aa-pipe-spec-box">
                <span className="aa-mono aa-pipe-spec-k">INPUTS</span>
                <span>{stage.inputs}</span>
              </div>
              <div className="aa-pipe-spec-box">
                <span className="aa-mono aa-pipe-spec-k">OUTPUTS</span>
                <span>{stage.outputs}</span>
              </div>
              <div className="aa-pipe-spec-box aa-pipe-spec-guard">
                <span className="aa-mono aa-pipe-spec-k">
                  <ShieldCheck size={12} style={{ display: "inline", verticalAlign: "-2px", marginRight: 5 }} />
                  SAFETY / DESIGN INVARIANT
                </span>
                <span>{stage.guarantee}</span>
              </div>
            </div>
          </div>
        </div>

        {/* 4 Key Engineering Tradeoffs & Decisions */}
        <div className="aa-decisions-head">
          <div>
            <div className="aa-label" style={{ marginBottom: 6 }}>
              Key Tradeoffs &amp; Problem Solving
            </div>
            <h3 style={{ fontWeight: 900, fontSize: "clamp(22px, 3cqi, 32px)", letterSpacing: "-0.025em" }}>
              Constraints solved across vision, power, CAD &amp; DevOps.
            </h3>
          </div>
          <span className="aa-mono" style={{ color: "var(--aa-muted)", display: "inline-flex", alignItems: "center", gap: 6 }}>
            <Cpu size={14} />
            EVERY CLAIM BACKED BY REPO SOURCE &amp; TESTS
          </span>
        </div>

        <div className="aa-decisions-grid">
          {ENGINEERING_DECISIONS.map((dec) => (
            <article key={dec.code} className="aa-decision-card">
              <div className="aa-decision-top">
                <span className="aa-mono aa-decision-code">{dec.code}</span>
                <span className="aa-label">{dec.domain}</span>
              </div>

              <h4 className="aa-decision-title">{dec.title}</h4>

              <div className="aa-decision-block">
                <span className="aa-mono aa-decision-k">Challenge</span>
                <p>{dec.challenge}</p>
              </div>

              <div className="aa-decision-block">
                <span className="aa-mono aa-decision-k">Engineered Solution</span>
                <p>{dec.solution}</p>
              </div>

              <div className="aa-decision-outcome">
                <CheckCircle2 size={15} className="aa-decision-check" aria-hidden="true" />
                <span>{dec.outcome}</span>
              </div>

              <div className="aa-decision-foot">
                <code className="aa-mono" style={{ color: "var(--aa-muted)", textTransform: "none" }}>
                  {dec.fileLabel}
                </code>
                <a href={dec.href} target="_blank" rel="noreferrer" className="aa-label aa-inline-link">
                  Read Source <ArrowUpRight size={13} />
                </a>
              </div>
            </article>
          ))}
        </div>
      </div>
    </section>
  )
}
