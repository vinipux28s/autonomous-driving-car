import * as React from "react"
import { ArrowUpRight, Check, Code2, Copy, Cpu, FileCheck2, GitBranch, Layers, Terminal } from "lucide-react"
import { REPO_LINKS, type PosterPalette } from "../data/projectData"
import { BubbleCanvas, LogoMark } from "./BubbleCanvas"

type DeployTab = "sim" | "pi5" | "verify"

const COMMANDS: Record<DeployTab, { label: string; badge: string; lines: string[] }> = {
  sim: {
    label: "Desktop Simulator",
    badge: "Python 3.10+ · NumPy · OpenCV",
    lines: [
      "git clone https://gitlab.com/vinipux28/autonomous-car.git && cd autonomous-car",
      "python -m pip install -e .",
      "python -m autocar                       # 60 FPS interactive control lab",
      "python -m autocar --scenario red        # Crosswalk + traffic light",
      "python -m autocar --scenario barrier    # Blockbar gate mission",
      "python -m autocar --scenario pedestrian # Sudden pedestrian mission",
      "python -m autocar --scenario gap        # 15 cm lane discontinuity",
    ],
  },
  pi5: {
    label: "Raspberry Pi 5 Hardware",
    badge: "Picamera2 · gpiozero · lgpio 10 kHz",
    lines: [
      "sudo apt install python3-venv python3-picamera2 python3-gpiozero python3-lgpio gpiod",
      "python3 -m venv --system-site-packages .venv && . .venv/bin/activate",
      'python -m pip install -e ".[hardware]"',
      "python -m autocar --mode csi --hardware --config config.example.json",
    ],
  },
  verify: {
    label: "Verification & CAD",
    badge: "31 Unit Tests · 7 Acceptance · 13 CAD",
    lines: [
      "python -m unittest discover -s tests -v",
      "python -m autocar --verify",
      "python -m unittest discover -s iroc-chassis/scripts -p test_validation.py -v",
      "python iroc-chassis/scripts/check_annotations.py",
    ],
  },
}

const PRINT_FILES = [
  { file: "bottom_plate.stl", qty: "1×", note: "4 mm lower deck, integral N20 cradles & tie grooves" },
  { file: "top_plate.stl", qty: "1×", note: "4 mm ribbed upper deck for Pi 5, driver & buck" },
  { file: "motor_caps.stl", qty: "4×", note: "M3×20 clamp caps over all four N20 motors" },
  { file: "buck_carrier.stl", qty: "1×", note: "Slotted XL4015 carrier with 8 mm spacer mounts" },
  { file: "driver_carrier.stl + retainer", qty: "2×", note: "M2 edge-clamped TB6612FNG holder (headers clear)" },
  { file: "camera_mast.stl + carrier", qty: "2×", note: "M3×45 horizontal pivot set to 25° downward pitch" },
]

const AUDIT_LINKS = [
  { label: "GitLab Repository", sub: "Full source, CAD & web", href: REPO_LINKS.gitlab, icon: "code" as const },
  { label: "CI/CD Pipelines", sub: "Multi-arch ARM64 Docker", href: REPO_LINKS.gitlabPipelines, icon: "branch" as const },
  { label: "Unit Test Log (31/31)", sub: "reports/pi5-tests.txt", href: `${REPO_LINKS.gitlabBlob}/reports/pi5-tests.txt`, icon: "check" as const },
  { label: "CAD Report (35/35)", sub: "validation_report.md", href: `${REPO_LINKS.gitlabBlob}/iroc-chassis/builds/practical/latest/validation_report.md`, icon: "check" as const },
]

export function DeployAndFooter({ pal, reduced }: { pal: PosterPalette; reduced: boolean }) {
  const [tab, setTab] = React.useState<DeployTab>("sim")
  const [copied, setCopied] = React.useState(false)
  const footerMask = React.useMemo(() => ({ kind: "logo" as const, cx: 0.14, cy: 0.52, size: 0.95, bar: false }), [])

  const activeCmd = COMMANDS[tab]
  const codeText = activeCmd.lines.join("\n")

  const copyCode = async () => {
    try {
      await navigator.clipboard.writeText(codeText)
      setCopied(true)
      window.setTimeout(() => setCopied(false), 1800)
    } catch {
      setCopied(false)
    }
  }

  return (
    <>
      <section id="deploy" className="aa-sec aa-pad" style={{ borderTop: "1px solid var(--aa-line)" }}>
        <div className="aa-in">
          <div className="aa-meta aa-mono">
            <span>06 / BUILD, VERIFY &amp; SOURCE</span>
            <span>LOCAL PYTHON STACK · PRINT-READY OPENSCAD v009</span>
            <span>ZERO CLOUD DEPENDENCIES</span>
          </div>

          <h2 className="aa-h2">Audit the code. Run the stack.</h2>
          <p className="aa-lede">
            Everything in this case study is reproducible offline — inspect the source, CI/CD pipelines,
            and raw test reports directly, launch the 60 FPS control lab on any desktop, or slice the 8
            watertight PETG STL files.
          </p>

          {/* Direct Recruiter / Reviewer Audit Strip */}
          <div className="aa-audit-grid">
            {AUDIT_LINKS.map((item) => (
              <a
                key={item.label}
                href={item.href}
                target="_blank"
                rel="noreferrer"
                className="aa-audit-card"
              >
                <div className="aa-audit-top">
                  {item.icon === "code" && <Code2 size={16} style={{ color: "var(--aa-blue)" }} />}
                  {item.icon === "branch" && <GitBranch size={16} style={{ color: "var(--aa-blue)" }} />}
                  {item.icon === "check" && <FileCheck2 size={16} style={{ color: "var(--aa-blue)" }} />}
                  <ArrowUpRight size={15} className="aa-audit-arrow" />
                </div>
                <div className="aa-audit-title">{item.label}</div>
                <div className="aa-mono" style={{ color: "var(--aa-muted)" }}>{item.sub}</div>
              </a>
            ))}
          </div>

          <div className="aa-deploy-grid">
            {/* Interactive CLI Quickstart */}
            <div className="aa-panel" style={{ marginTop: 0 }}>
              <div className="aa-telem-head">
                <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
                  <Terminal size={17} style={{ color: "var(--aa-blue)" }} />
                  <span className="aa-label">CLI Quickstart</span>
                </div>
                <button type="button" className="aa-tab" onClick={copyCode} aria-label="Copy shell commands">
                  <span style={{ display: "inline-flex", alignItems: "center", gap: 6 }}>
                    {copied ? <Check size={13} /> : <Copy size={13} />}
                    {copied ? "Copied" : "Copy"}
                  </span>
                </button>
              </div>

              <div className="aa-tabs" role="tablist" aria-label="Command category" style={{ marginBottom: 14 }}>
                {(["sim", "pi5", "verify"] as const).map((key) => (
                  <button
                    key={key}
                    type="button"
                    role="tab"
                    aria-selected={tab === key}
                    className="aa-tab"
                    data-active={tab === key}
                    onClick={() => {
                      setTab(key)
                      setCopied(false)
                    }}
                  >
                    {COMMANDS[key].label}
                  </button>
                ))}
              </div>

              <div className="aa-code-box">
                <div className="aa-code-head aa-mono">
                  <span>BASH</span>
                  <span>{activeCmd.badge}</span>
                </div>
                <pre className="aa-pre">
                  <code>{codeText}</code>
                </pre>
              </div>
            </div>

            {/* 3D Print Package Summary */}
            <div className="aa-panel" style={{ marginTop: 0 }}>
              <div className="aa-telem-head">
                <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
                  <Layers size={17} style={{ color: "var(--aa-blue)" }} />
                  <span className="aa-label">Printable Package · v009 / v010</span>
                </div>
                <span className="aa-pass">8 STLS · 11 PARTS</span>
              </div>

              <div className="aa-print-specs aa-mono">
                <span><Cpu size={12} style={{ display: "inline", verticalAlign: "-2px", marginRight: 5 }} />PETG · 0.4 MM NOZZLE</span>
                <span>0.20 MM LAYERS · 5 WALLS · 35% GYROID</span>
              </div>

              <ul className="aa-stl-list">
                {PRINT_FILES.map((item) => (
                  <li key={item.file} className="aa-stl-row">
                    <div>
                      <code className="aa-mono" style={{ color: "var(--aa-ink)", fontWeight: 700, textTransform: "none" }}>
                        {item.file}
                      </code>
                      <div style={{ fontSize: 12.5, color: "var(--aa-muted)", marginTop: 2 }}>{item.note}</div>
                    </div>
                    <span className="aa-mono" style={{ color: "var(--aa-blue)", fontWeight: 700 }}>{item.qty}</span>
                  </li>
                ))}
              </ul>
            </div>
          </div>
        </div>
      </section>

      {/* Bubble Poster Footer */}
      <footer className="aa-footer">
        <div className="aa-band" style={{ height: "clamp(150px, 20cqi, 240px)" }}>
          <BubbleCanvas seed={777} colors={pal.colors} density={1.3} scale={0.55} mask={footerMask} reduced={reduced} />
          <div className="aa-in" style={{ textAlign: "right" }}>
            <div className="aa-band-title" style={{ fontSize: "clamp(28px, 5.2cqi, 68px)" }}>
              READY FOR VIENNA.
            </div>
          </div>
        </div>

        <div className="aa-in">
          <div className="aa-footer-bar">
            <div style={{ display: "flex", alignItems: "center", gap: 10, flexWrap: "wrap" }}>
              <LogoMark size={26} reduced={reduced} />
              <span style={{ fontWeight: 800 }}>AUTOCAR. #009</span>
              <span className="aa-mono" style={{ color: "var(--aa-muted)" }}>
                · IROC VIENNA 2026/27 · PALETTE: {pal.name}
              </span>
            </div>
            <div className="aa-mono" style={{ display: "flex", flexWrap: "wrap", gap: 16, color: "var(--aa-muted)" }}>
              <a href={REPO_LINKS.gitlab} target="_blank" rel="noreferrer" style={{ color: "var(--aa-blue)", fontWeight: 700 }}>
                GitLab ↗
              </a>
              <a href={REPO_LINKS.github} target="_blank" rel="noreferrer">
                GitHub ↗
              </a>
              <a href="#top">Top ↑</a>
              <a href="#demo">Demo</a>
              <a href="#architecture">Architecture</a>
              <a href="#gallery">Gallery</a>
              <a href="#telemetry">Telemetry</a>
              <a href="#deploy">Deploy</a>
            </div>
          </div>
        </div>
      </footer>
    </>
  )
}
