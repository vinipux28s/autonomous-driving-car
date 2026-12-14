import * as React from "react"
import { Play, Volume2 } from "lucide-react"
import { DEMO_VIDEOS } from "../data/projectData"

const RIBBON_A = [
  "IROC VIENNA 2026/27",
  "CHASSIS v009 / v010",
  "RASPBERRY PI 5",
  "IMX219-120 WIDE CSI",
  "TB6612FNG SINGLE DRIVER",
  "10 KHZ LGPIO PWM",
  "50% 3S DUTY CEILING",
]

const RIBBON_B = [
  "BLOCKBAR WAIT",
  "15 CM LANE GAP HOLD",
  "RED -> GREEN CROSSWALK",
  "SUDDEN LEGO PEDESTRIAN",
  "7.47 MM MAX OFFSET",
  "31/31 UNIT TESTS PASS",
  "35/35 CAD CHECKS PASS",
]

export function DemoTheater() {
  const [selectedId, setSelectedId] = React.useState(DEMO_VIDEOS[0].id)
  const [currentTime, setCurrentTime] = React.useState(0)
  const videoRef = React.useRef<HTMLVideoElement | null>(null)

  const current = DEMO_VIDEOS.find((v) => v.id === selectedId) ?? DEMO_VIDEOS[0]

  const switchVideo = (id: string) => {
    setSelectedId(id)
    setCurrentTime(0)
    const v = videoRef.current
    if (v) {
      v.pause()
      v.currentTime = 0
    }
  }

  const jumpTo = (sec: number) => {
    const v = videoRef.current
    if (!v) return
    v.currentTime = sec
    void v.play().catch(() => {})
  }

  return (
    <section id="demo" className="aa-sec">
      {/* Crossing Marquee Ribbons (signature motif from bubble-poster reference) */}
      <div className="aa-ribbons-stage" aria-hidden="true">
        <div className="aa-ribbons-bg-type">ULTIMATE DEMO</div>
        <div className="aa-ribbon aa-ribbon-a">
          <div className="aa-marq-track">
            {[...RIBBON_A, ...RIBBON_A].map((item, i) => (
              <span key={i}>{item} ·</span>
            ))}
          </div>
          <div className="aa-marq-track">
            {[...RIBBON_A, ...RIBBON_A].map((item, i) => (
              <span key={i}>{item} ·</span>
            ))}
          </div>
        </div>
        <div className="aa-ribbon aa-ribbon-b">
          <div className="aa-marq-track">
            {[...RIBBON_B, ...RIBBON_B].map((item, i) => (
              <span key={i}>{item} ✦</span>
            ))}
          </div>
          <div className="aa-marq-track">
            {[...RIBBON_B, ...RIBBON_B].map((item, i) => (
              <span key={i}>{item} ✦</span>
            ))}
          </div>
        </div>
      </div>

      {/* Main Theater */}
      <div className="aa-pad">
        <div className="aa-in">
          <div className="aa-meta aa-mono">
            <span>02 / ULTIMATE DEMO THEATER</span>
            <span>HANDHELD FLOOR RUN + LIVE OPENCV HUD</span>
            <span>NATIVE MOTOR &amp; SERVO AUDIO</span>
          </div>

          <h2 className="aa-h2">Watch every mission execute live.</h2>
          <p className="aa-lede">{current.summary}</p>

          <div className="aa-theater-shell">
            <div className="aa-theater-bar">
              <div className="aa-tabs" role="tablist" aria-label="Demo video cuts">
                {DEMO_VIDEOS.map((vid) => (
                  <button
                    key={vid.id}
                    type="button"
                    role="tab"
                    aria-selected={vid.id === current.id}
                    className="aa-tab"
                    data-active={vid.id === current.id}
                    onClick={() => switchVideo(vid.id)}
                  >
                    {vid.label}
                  </button>
                ))}
              </div>
              <span className="aa-mono" style={{ display: "inline-flex", alignItems: "center", gap: 6, color: "var(--aa-muted)" }}>
                <Volume2 size={14} />
                {current.badge}
              </span>
            </div>

            <div className="aa-video-wrap">
              <video
                ref={videoRef}
                key={current.src}
                src={current.src}
                poster={current.poster}
                controls
                playsInline
                preload="metadata"
                onTimeUpdate={(e) => setCurrentTime(e.currentTarget.currentTime)}
              />
            </div>

            <div className="aa-chapters" role="group" aria-label="Jump to mission chapter">
              {current.chapters.map((ch) => {
                const active = currentTime >= ch.startSec && currentTime < ch.endSec
                return (
                  <button
                    key={ch.code}
                    type="button"
                    className="aa-chapter"
                    data-active={active}
                    onClick={() => jumpTo(ch.startSec)}
                  >
                    <div className="aa-chapter-code aa-mono">
                      <span>CH {ch.code}</span>
                      <span style={{ display: "inline-flex", alignItems: "center", gap: 4 }}>
                        <Play size={11} /> {ch.startSec.toFixed(1)}s
                      </span>
                    </div>
                    <div className="aa-chapter-title">{ch.title}</div>
                    <div className="aa-chapter-sub">{ch.sub}</div>
                  </button>
                )
              })}
            </div>
          </div>
        </div>
      </div>
    </section>
  )
}
