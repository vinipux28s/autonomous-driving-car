"""Generate clean English engineering diagrams (SVG) and real telemetry charts (PNG).

Outputs:
  - docs/showcase/diagrams/wiring-pinout.svg
  - docs/showcase/diagrams/iroc-envelope.svg
  - docs/showcase/charts/telemetry-run.png
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
TELEMETRY_PATH = ROOT / "docs" / "showcase" / "telemetry" / "full-mission-telemetry.jsonl"
EVENTS_PATH = ROOT / "docs" / "showcase" / "telemetry" / "mission-events.json"
OUT_CHART = ROOT / "docs" / "showcase" / "charts" / "telemetry-run.png"
OUT_WIRING = ROOT / "docs" / "showcase" / "diagrams" / "wiring-pinout.svg"
OUT_ENVELOPE = ROOT / "docs" / "showcase" / "diagrams" / "iroc-envelope.svg"


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "/usr/share/fonts/open-sans/OpenSans-Bold.ttf" if bold else "/usr/share/fonts/open-sans/OpenSans-Regular.ttf",
        "/usr/share/fonts/liberation-sans-fonts/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/liberation-sans-fonts/LiberationSans-Regular.ttf",
        "/usr/share/fonts/open-sans/OpenSans-Regular.ttf",
        "/usr/share/fonts/abattis-cantarell-fonts/Cantarell-Bold.otf" if bold else "/usr/share/fonts/abattis-cantarell-fonts/Cantarell-Regular.otf",
        "/usr/share/fonts/google-droid-sans-fonts/DroidSansFallbackFull.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def write_wiring_svg() -> None:
    OUT_WIRING.parent.mkdir(parents=True, exist_ok=True)
    svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 660" width="1200" height="660" font-family="Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#0f172a"/>
      <stop offset="100%" stop-color="#1e293b"/>
    </linearGradient>
    <filter id="shadow" x="-10%" y="-10%" width="120%" height="120%">
      <feDropShadow dx="0" dy="4" stdDeviation="6" flood-color="#000000" flood-opacity="0.35"/>
    </filter>
  </defs>

  <rect width="1200" height="660" rx="18" fill="url(#bg)"/>
  <text x="42" y="54" fill="#f8fafc" font-size="26" font-weight="700">Electrical Architecture &amp; Single-Driver GPIO Pinout</text>
  <text x="42" y="82" fill="#94a3b8" font-size="14">Chassis v009 / v010  •  3S 18650 (11.1 V nom / 12.6 V max)  •  Raspberry Pi 5 (lgpio 10 kHz PWM, 50% duty cap)</text>

  <!-- Legend -->
  <g transform="translate(780, 38)" font-size="12" fill="#cbd5e1">
    <line x1="0" y1="8" x2="26" y2="8" stroke="#ef4444" stroke-width="3.5"/><text x="34" y="12">3S Battery (+11.1–12.6 V)</text>
    <line x1="200" y1="8" x2="226" y2="8" stroke="#f59e0b" stroke-width="3.5"/><text x="234" y="12">5.1 V Regulated</text>
    <line x1="0" y1="30" x2="26" y2="30" stroke="#38bdf8" stroke-width="2.5"/><text x="34" y="34">GPIO Logic / PWM (3.3 V)</text>
    <line x1="200" y1="30" x2="226" y2="30" stroke="#94a3b8" stroke-width="3" stroke-dasharray="6,4"/><text x="234" y="34">Common Ground</text>
  </g>

  <!-- 3S Battery -->
  <g transform="translate(42, 130)" filter="url(#shadow)">
    <rect width="210" height="150" rx="12" fill="#1e3a5f" stroke="#38bdf8" stroke-width="2"/>
    <text x="18" y="32" fill="#f8fafc" font-size="16" font-weight="700">3S 18650 Pack</text>
    <text x="18" y="54" fill="#bae6fd" font-size="12">11.1 V nom / 12.6 V full</text>
    <text x="18" y="74" fill="#bae6fd" font-size="12">3000 mAh • 2× 300 mm ties</text>
    <rect x="18" y="96" width="174" height="36" rx="6" fill="#0f172a" stroke="#ef4444" stroke-width="1.5"/>
    <text x="30" y="119" fill="#fca5a5" font-size="12" font-weight="600">Inline Main Rocker Switch</text>
  </g>

  <!-- XL4015 Buck Converter -->
  <g transform="translate(42, 360)" filter="url(#shadow)">
    <rect width="230" height="165" rx="12" fill="#14532d" stroke="#22c55e" stroke-width="2"/>
    <text x="18" y="32" fill="#f8fafc" font-size="16" font-weight="700">XL4015 CC/CV Buck</text>
    <text x="18" y="54" fill="#bbf7d0" font-size="12">Elevated on 4× 8 mm spacers</text>
    <text x="18" y="78" fill="#e2e8f0" font-size="12">IN+  ←  3S Post-Switch (+)</text>
    <text x="18" y="98" fill="#e2e8f0" font-size="12">IN− / OUT−  ↔  GND Star</text>
    <text x="18" y="122" fill="#fde047" font-size="13" font-weight="700">OUT+  →  5.0–5.1 V Rail</text>
    <text x="18" y="144" fill="#86efac" font-size="11">Powers Pi 5 via Header Pins 2 &amp; 4</text>
  </g>

  <!-- Raspberry Pi 5 -->
  <g transform="translate(350, 130)" filter="url(#shadow)">
    <rect width="310" height="395" rx="12" fill="#1e293b" stroke="#22c55e" stroke-width="2.2"/>
    <rect width="310" height="48" rx="12" fill="#15803d"/>
    <text x="18" y="30" fill="#ffffff" font-size="17" font-weight="700">Raspberry Pi 5 (85 × 56 mm)</text>
    <text x="18" y="72" fill="#cbd5e1" font-size="12" font-weight="600">Power &amp; Logic Header (40-pin GPIO)</text>
    <g font-size="12" font-family="monospace">
      <text x="18" y="100" fill="#fde047">Pin 2 / 4   5.1 V IN   ← XL4015 OUT+</text>
      <text x="18" y="122" fill="#94a3b8">Pin 6 / 9   GND        ↔ Common GND</text>
      <text x="18" y="144" fill="#86efac">Pin 1       3.3 V OUT  → TB6612 VCC</text>
      <line x1="18" y1="158" x2="292" y2="158" stroke="#334155" stroke-width="1"/>
      <text x="18" y="182" fill="#38bdf8">Pin 29  BCM  5  →  AIN1 (Left dir)</text>
      <text x="18" y="204" fill="#38bdf8">Pin 31  BCM  6  →  AIN2 (Left dir)</text>
      <text x="18" y="226" fill="#60a5fa">Pin 32  BCM 12  →  PWMA (10 kHz)</text>
      <text x="18" y="254" fill="#a78bfa">Pin 40  BCM 21  →  BIN1 (Right dir)</text>
      <text x="18" y="276" fill="#a78bfa">Pin 37  BCM 26  →  BIN2 (Right dir)</text>
      <text x="18" y="298" fill="#c084fc">Pin 33  BCM 13  →  PWMB (10 kHz)</text>
      <text x="18" y="326" fill="#f472b6">Pin 15  BCM 22  →  STBY (Active HIGH)</text>
      <line x1="18" y1="342" x2="292" y2="342" stroke="#334155" stroke-width="1"/>
      <text x="18" y="366" fill="#fbbf24">CSI-0   22-to-15 FPC  ↔  IMX219-120</text>
      <text x="18" y="384" fill="#94a3b8">Pin 16/18  BCM 23/24  (Optional HC-SR04)</text>
    </g>
  </g>

  <!-- IMX219 Camera -->
  <g transform="translate(350, 555)" filter="url(#shadow)">
    <rect width="310" height="72" rx="10" fill="#292524" stroke="#f59e0b" stroke-width="1.8"/>
    <text x="18" y="28" fill="#fef3c7" font-size="15" font-weight="700">IMX219-120 Wide-Angle CSI Camera</text>
    <text x="18" y="50" fill="#cbd5e1" font-size="12">120° diag FOV • 25° pitch down • Picamera2 RGB888</text>
  </g>

  <!-- TB6612FNG Driver -->
  <g transform="translate(740, 160)" filter="url(#shadow)">
    <rect width="215" height="230" rx="12" fill="#7f1d1d" stroke="#f87171" stroke-width="2"/>
    <text x="18" y="32" fill="#ffffff" font-size="16" font-weight="700">TB6612FNG Driver</text>
    <text x="18" y="52" fill="#fecaca" font-size="11.5">1 active board (M2 edge retainer)</text>
    <text x="18" y="82" fill="#fca5a5" font-size="12" font-weight="600">VM   ← 3S Battery (+12.6 V)</text>
    <text x="18" y="102" fill="#86efac" font-size="12">VCC  ← Pi 5 3.3 V Logic</text>
    <text x="18" y="122" fill="#cbd5e1" font-size="12">GND  ↔ Common Ground</text>
    <line x1="18" y1="138" x2="197" y2="138" stroke="#991b1b" stroke-width="1"/>
    <text x="18" y="162" fill="#fde68a" font-size="12" font-weight="600">Ch A (AO1/AO2) → Left Pair</text>
    <text x="18" y="184" fill="#fde68a" font-size="12" font-weight="600">Ch B (BO1/BO2) → Right Pair</text>
    <text x="18" y="212" fill="#fecaca" font-size="11">50% PWM cap • 200 ms ramp</text>
  </g>

  <!-- Left & Right Motor Pairs -->
  <g transform="translate(1010, 145)" filter="url(#shadow)">
    <rect width="155" height="115" rx="10" fill="#334155" stroke="#fbbf24" stroke-width="2"/>
    <text x="14" y="28" fill="#fef3c7" font-size="14" font-weight="700">Left Motors (×2)</text>
    <text x="14" y="50" fill="#e2e8f0" font-size="12">FL + RL N20 (6 V)</text>
    <text x="14" y="70" fill="#94a3b8" font-size="11.5">Wired in parallel</text>
    <text x="14" y="92" fill="#fde68a" font-size="11.5">43 × 19 mm tires</text>
  </g>

  <g transform="translate(1010, 290)" filter="url(#shadow)">
    <rect width="155" height="115" rx="10" fill="#334155" stroke="#fbbf24" stroke-width="2"/>
    <text x="14" y="28" fill="#fef3c7" font-size="14" font-weight="700">Right Motors (×2)</text>
    <text x="14" y="50" fill="#e2e8f0" font-size="12">FR + RR N20 (6 V)</text>
    <text x="14" y="70" fill="#94a3b8" font-size="11.5">Parallel (mirrored)</text>
    <text x="14" y="92" fill="#fde68a" font-size="11.5">43 × 19 mm tires</text>
  </g>

  <!-- Safety box -->
  <g transform="translate(740, 445)" filter="url(#shadow)">
    <rect width="425" height="182" rx="12" fill="#0f172a" stroke="#475569" stroke-width="1.5"/>
    <text x="20" y="30" fill="#f8fafc" font-size="15" font-weight="700">Software Protection &amp; Drive Limits</text>
    <text x="20" y="56" fill="#cbd5e1" font-size="12.5">• Hard 50% PWM ceiling (127/255) for 6 V motors on 3S pack</text>
    <text x="20" y="80" fill="#cbd5e1" font-size="12.5">• 200 ms soft-start ramp / 375 ms ordinary deceleration</text>
    <text x="20" y="104" fill="#cbd5e1" font-size="12.5">• 250 ms neutral dwell before any direction reversal</text>
    <text x="20" y="128" fill="#cbd5e1" font-size="12.5">• Immediate coast on Emergency Stop, EOF, or 250 ms watchdog</text>
    <text x="20" y="152" fill="#94a3b8" font-size="11.5">Backend: gpiozero LGPIOFactory (Pi 5 RP1, 10 kHz PWM)</text>
  </g>

  <!-- Wiring lines -->
  <!-- 3S to XL4015 -->
  <path d="M 140 280 L 140 360" stroke="#ef4444" stroke-width="3.5" fill="none"/>
  <path d="M 165 280 L 165 360" stroke="#94a3b8" stroke-width="3" stroke-dasharray="6,4" fill="none"/>
  <!-- 3S to TB6612 VM -->
  <path d="M 252 175 L 305 175 L 305 108 L 845 108 L 845 160" stroke="#ef4444" stroke-width="3.5" fill="none"/>
  <!-- XL4015 5.1V to Pi 5 -->
  <path d="M 272 440 L 315 440 L 315 225 L 350 225" stroke="#f59e0b" stroke-width="3.5" fill="none"/>
  <path d="M 272 462 L 328 462 L 328 248 L 350 248" stroke="#94a3b8" stroke-width="3" stroke-dasharray="6,4" fill="none"/>
  <!-- Pi 5 to Camera -->
  <path d="M 505 525 L 505 555" stroke="#fbbf24" stroke-width="5" fill="none"/>
  <!-- Pi 5 GPIO to TB6612 -->
  <path d="M 660 285 L 740 285" stroke="#38bdf8" stroke-width="3" fill="none"/>
  <path d="M 660 302 L 740 302" stroke="#a78bfa" stroke-width="3" fill="none"/>
  <path d="M 660 319 L 740 319" stroke="#f472b6" stroke-width="2.5" fill="none"/>
  <path d="M 660 268 L 740 268" stroke="#22c55e" stroke-width="2.5" fill="none"/>
  <!-- TB6612 to Motors -->
  <path d="M 955 245 L 982 245 L 982 202 L 1010 202" stroke="#fbbf24" stroke-width="3.5" fill="none"/>
  <path d="M 955 315 L 982 315 L 982 347 L 1010 347" stroke="#fbbf24" stroke-width="3.5" fill="none"/>
</svg>
"""
    OUT_WIRING.write_text(svg, encoding="utf-8")


def write_envelope_svg() -> None:
    OUT_ENVELOPE.parent.mkdir(parents=True, exist_ok=True)
    svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 460" width="1120" height="460" font-family="Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif">
  <rect width="1120" height="460" rx="18" fill="#0f172a"/>
  <text x="40" y="48" fill="#f8fafc" font-size="24" font-weight="700">IROC Vienna 2026/27 Envelope Compliance (Clause 2.2.1.1)</text>
  <text x="40" y="74" fill="#94a3b8" font-size="14">Robot fits conservatively under 180 mm on EVERY axis — orientation-independent compliance with 180 × 200 × 250 mm limit</text>

  <!-- Top view box -->
  <g transform="translate(50, 110)">
    <text x="0" y="0" fill="#cbd5e1" font-size="14" font-weight="600">TOP-DOWN FOOTPRINT (Width × Length)</text>
    <!-- Allowed 180x200 box (scale 1.35 px/mm) -->
    <rect x="0" y="18" width="243" height="270" rx="6" fill="none" stroke="#ef4444" stroke-width="2" stroke-dasharray="8,5"/>
    <text x="252" y="38" fill="#fca5a5" font-size="12">IROC Max: 180 × 200 mm</text>
    <!-- Actual 149x176 car -->
    <rect x="21" y="34" width="201" height="238" rx="10" fill="#1e3a5f" stroke="#38bdf8" stroke-width="2.5"/>
    <!-- Wheels -->
    <rect x="6" y="56" width="24" height="58" rx="4" fill="#334155" stroke="#94a3b8"/>
    <rect x="213" y="56" width="24" height="58" rx="4" fill="#334155" stroke="#94a3b8"/>
    <rect x="6" y="190" width="24" height="58" rx="4" fill="#334155" stroke="#94a3b8"/>
    <rect x="213" y="190" width="24" height="58" rx="4" fill="#334155" stroke="#94a3b8"/>
    <text x="121" y="148" fill="#f8fafc" font-size="16" font-weight="700" text-anchor="middle">149 × 176 mm</text>
    <text x="121" y="170" fill="#7dd3fc" font-size="12" text-anchor="middle">Wheelbase 130 / Track 130</text>
    <text x="121" y="314" fill="#4ade80" font-size="13" font-weight="600" text-anchor="middle">PASS  (-31 mm W / -24 mm L margin)</text>
  </g>

  <!-- Side view box -->
  <g transform="translate(470, 110)">
    <text x="0" y="0" fill="#cbd5e1" font-size="14" font-weight="600">SIDE ELEVATION (Length × Height)</text>
    <!-- Allowed 200x250 box (scale 1.05 px/mm) -->
    <rect x="0" y="18" width="210" height="262" rx="6" fill="none" stroke="#ef4444" stroke-width="2" stroke-dasharray="8,5"/>
    <text x="218" y="38" fill="#fca5a5" font-size="12">IROC Max Height: 250 mm</text>
    <!-- Ground line -->
    <line x1="-15" y1="280" x2="240" y2="280" stroke="#64748b" stroke-width="2"/>
    <!-- Actual car 176x116.7 -->
    <rect x="12" y="157" width="185" height="114" rx="8" fill="#1e3a5f" stroke="#38bdf8" stroke-width="2.5"/>
    <!-- Lower clearance bar -->
    <rect x="12" y="271" width="185" height="9" fill="#0f172a"/>
    <circle cx="46" cy="257" r="23" fill="#334155" stroke="#94a3b8" stroke-width="2"/>
    <circle cx="164" cy="257" r="23" fill="#334155" stroke="#94a3b8" stroke-width="2"/>
    <text x="104" y="205" fill="#f8fafc" font-size="15" font-weight="700" text-anchor="middle">H = 116.73 mm</text>
    <text x="104" y="226" fill="#7dd3fc" font-size="12" text-anchor="middle">8 mm ground clearance</text>
    <text x="105" y="314" fill="#4ade80" font-size="13" font-weight="600" text-anchor="middle">PASS  (-133 mm height margin)</text>
  </g>

  <!-- Key Specs Card -->
  <g transform="translate(800, 118)">
    <rect width="285" height="275" rx="12" fill="#1e293b" stroke="#334155" stroke-width="1.5"/>
    <text x="20" y="34" fill="#f8fafc" font-size="16" font-weight="700">Verified v009 / v010 Specs</text>
    <g font-size="13" fill="#cbd5e1">
      <text x="20" y="68">Dimensions:  149 × 176 × 116.7 mm</text>
      <text x="20" y="94">Deck Thickness:  4.0 mm PETG</text>
      <text x="20" y="120">Inter-Deck Gap:  35 mm M3 spacers</text>
      <text x="20" y="146">Ground Clearance:  8.0 mm nominal</text>
      <text x="20" y="172">Wheels:  4× 43 × 19 mm (K346)</text>
      <text x="20" y="198">Est. Mass:  621.5 g (208.5 g PETG)</text>
      <text x="20" y="224">CAD Validation:  35 / 35 checks PASS</text>
      <text x="20" y="250" fill="#4ade80" font-weight="600">STLs:  8 print files (11 parts)</text>
    </g>
  </g>
</svg>
"""
    OUT_ENVELOPE.write_text(svg, encoding="utf-8")


def render_telemetry_chart() -> None:
    if not TELEMETRY_PATH.exists() or not EVENTS_PATH.exists():
        raise FileNotFoundError("Run scripts/run_showcase_mission.py before generating charts.")

    records = [json.loads(line) for line in TELEMETRY_PATH.read_text(encoding="utf-8").splitlines() if line.strip()]
    summary = json.loads(EVENTS_PATH.read_text(encoding="utf-8"))
    events = summary["events"]

    W, H = 1600, 960
    img = Image.new("RGB", (W, H), (15, 23, 42))
    draw = ImageDraw.Draw(img)

    f_title = load_font(30, bold=True)
    f_sub = load_font(16, bold=False)
    f_h = load_font(18, bold=True)
    f_sm = load_font(13, bold=False)
    f_xs = load_font(12, bold=True)

    draw.text((48, 32), "Autonomous Full-Mission Run — Real autocar Telemetry", fill=(248, 250, 252), font=f_title)
    subtitle = (
        f"Duration {summary['duration_s']:.1f} s  •  Distance {summary['distance_m']:.2f} m  •  "
        f"Max lane offset {summary['max_center_offset_mm']:.2f} mm  •  "
        f"All wheels inside lane: {'YES' if summary['all_wheels_inside'] else 'NO'}  •  "
        f"Mean step {summary['mean_step_ms']:.2f} ms (p95 {summary['p95_step_ms']:.2f} ms)"
    )
    draw.text((48, 72), subtitle, fill=(148, 163, 184), font=f_sub)

    t_max = max(r["t"] for r in records)

    # Event shaded spans
    spans = []
    if "barrier_stop" in events and "barrier_open" in events:
        spans.append((events["barrier_stop"]["t"], events["barrier_open"]["t"], (245, 158, 11), "BARRIER WAIT"))
    if "gap_hold_start" in events and "gap_reacquired" in events:
        spans.append((events["gap_hold_start"]["t"], events["gap_reacquired"]["t"], (168, 85, 247), "15cm GAP"))
    if "red_light_stop" in events and "green_light_go" in events:
        spans.append((events["red_light_stop"]["t"], events["green_light_go"]["t"], (239, 68, 68), "RED LIGHT STOP"))
    if "pedestrian_stop" in events and "pedestrian_clear" in events:
        spans.append((events["pedestrian_stop"]["t"], events["pedestrian_clear"]["t"], (56, 189, 248), "LEGO PEDESTRIAN STOP"))

    panels = [
        ("1. Differential Motor PWM Output (Left vs Right, capped at 50% / 127)", 120, 355, -20, 145, [0, 40, 80, 120]),
        ("2. Lane Center Tracking Error (mm from IROC 200 mm Lane Center)", 410, 645, 0, 14, [0, 4, 8, 12]),
        ("3. Active Behavior Tree State & Per-Frame Compute Time (ms)", 700, 905, 0, 12, [0, 4, 8, 12]),
    ]

    x0, x1 = 100, W - 56

    def tx(t: float) -> int:
        return int(x0 + (t / t_max) * (x1 - x0))

    for idx, (title, py0, py1, ymin, ymax, yticks) in enumerate(panels):
        draw.rounded_rectangle((48, py0 - 8, W - 36, py1 + 22), radius=12, fill=(30, 41, 59), outline=(51, 65, 85), width=1)
        draw.text((68, py0 + 2), title, fill=(226, 232, 240), font=f_h)
        plot_y0, plot_y1 = py0 + 34, py1 - 6

        def ty(val: float) -> int:
            clamped = max(ymin, min(ymax, val))
            return int(plot_y1 - (clamped - ymin) / (ymax - ymin) * (plot_y1 - plot_y0))

        # Horizontal grid
        for yv in yticks:
            yy = ty(yv)
            draw.line((x0, yy, x1, yy), fill=(51, 65, 85), width=1)
            draw.text((58, yy - 7), f"{yv:3d}", fill=(148, 163, 184), font=f_sm)

        # Shaded mission spans
        for s0, s1, col, label in spans:
            sx0, sx1 = tx(s0), tx(s1)
            shade = tuple(int(c * 0.25 + 30 * 0.75) for c in col)
            draw.rectangle((sx0, plot_y0, max(sx1, sx0 + 4), plot_y1), fill=shade)
            draw.line((sx0, plot_y0, sx0, plot_y1), fill=col, width=2)
            if idx == 0:
                draw.text((sx0 + 6, plot_y0 + 6), label, fill=col, font=f_xs)

        # Plot data
        if idx == 0:
            pts_l = [(tx(r["t"]), ty(r["pwm_l"])) for r in records]
            pts_r = [(tx(r["t"]), ty(r["pwm_r"])) for r in records]
            draw.line(pts_l, fill=(56, 189, 248), width=3)
            draw.line(pts_r, fill=(251, 191, 36), width=3)
            # Legend
            draw.line((W - 310, py0 + 12, W - 282, py0 + 12), fill=(56, 189, 248), width=3)
            draw.text((W - 274, py0 + 4), "Left PWM", fill=(203, 213, 225), font=f_sm)
            draw.line((W - 180, py0 + 12, W - 152, py0 + 12), fill=(251, 191, 36), width=3)
            draw.text((W - 144, py0 + 4), "Right PWM", fill=(203, 213, 225), font=f_sm)
        elif idx == 1:
            pts_e = [(tx(r["t"]), ty(r["center_offset_mm"])) for r in records]
            draw.line(pts_e, fill=(52, 211, 153), width=3)
            # 10 mm reference line
            y10 = ty(10.0)
            draw.line((x0, y10, x1, y10), fill=(100, 116, 139), width=1)
            draw.text((x1 - 190, y10 - 18), "10 mm target band", fill=(148, 163, 184), font=f_sm)
        else:
            pts_ms = [(tx(r["t"]), ty(r["step_ms"])) for r in records[::2]]
            draw.line(pts_ms, fill=(192, 132, 252), width=2)
            # X-axis ticks
            for sec in range(0, int(t_max) + 1, 5):
                xx = tx(float(sec))
                draw.line((xx, plot_y1, xx, plot_y1 + 6), fill=(148, 163, 184), width=1)
                draw.text((xx - 10, plot_y1 + 8), f"{sec}s", fill=(148, 163, 184), font=f_sm)

    OUT_CHART.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT_CHART, "PNG", optimize=True)


def main() -> None:
    write_wiring_svg()
    write_envelope_svg()
    render_telemetry_chart()
    print("Generated:", OUT_WIRING, OUT_ENVELOPE, OUT_CHART)


if __name__ == "__main__":
    main()
