export type PaletteName = "cobalt" | "aurora" | "nebula" | "solar"

export interface PosterPalette {
  id: PaletteName
  name: string
  accent: string
  frame: string
  colors: string[]
}

export const PALETTES: Record<PaletteName, PosterPalette> = {
  cobalt: {
    id: "cobalt",
    name: "Cobalt",
    accent: "#2233ff",
    frame: "#8d9cff",
    colors: [
      "#2f47ff",
      "#1a2cff",
      "#3d63ff",
      "#1e88ff",
      "#27b4f5",
      "#12d0ff",
      "#1fe3c0",
      "#41ef96",
      "#7f93ff",
      "#b5c3ff",
      "#dfe6ff",
      "#0f1fc4",
      "#5a46ff",
    ],
  },
  aurora: {
    id: "aurora",
    name: "Aurora",
    accent: "#00876a",
    frame: "#86dcc2",
    colors: [
      "#00a884",
      "#007a63",
      "#00c49a",
      "#25e0a7",
      "#7ef5c4",
      "#00b3c7",
      "#1f8fff",
      "#a8f0d8",
      "#d9fff1",
      "#00594a",
      "#5be37f",
      "#c6f86a",
    ],
  },
  nebula: {
    id: "nebula",
    name: "Nebula",
    accent: "#6a22ff",
    frame: "#c3a8ff",
    colors: [
      "#6f3cff",
      "#4b1fd6",
      "#8f5bff",
      "#c04dff",
      "#ff4fd2",
      "#ff8ad9",
      "#3d6bff",
      "#b8a4ff",
      "#ead9ff",
      "#2a118f",
      "#ff6f91",
      "#7cd3ff",
    ],
  },
  solar: {
    id: "solar",
    name: "Solar",
    accent: "#e23d00",
    frame: "#ffb48c",
    colors: [
      "#ff5a1f",
      "#e23d00",
      "#ff7a00",
      "#ffa400",
      "#ffd23f",
      "#ff3d6e",
      "#ff8f6b",
      "#ffe08a",
      "#fff1cc",
      "#b52a00",
      "#ff5fa2",
      "#ffc2a1",
    ],
  },
}

export const PALETTE_ORDER: PaletteName[] = ["cobalt", "aurora", "nebula", "solar"]

export interface VerifiedStat {
  value: string
  label: string
  meta: string
}

export const VERIFIED_STATS: VerifiedStat[] = [
  { value: "31/31", label: "Unit & Hardware-Double Tests", meta: "Kinematics, ROI, lgpio, watchdog" },
  { value: "35/35", label: "OpenSCAD CAD Digital Checks", meta: "v009/v010 watertight STLs" },
  { value: "7.47 mm", label: "Peak Centerline Lane Offset", meta: "100% wheels inside 20 cm lane" },
  { value: "332 FPS", label: "Vision + Control Capacity", meta: "p95 tick 3.29 ms vs 16.7 ms budget" },
]

export interface DemoVideoOption {
  id: string
  label: string
  badge: string
  src: string
  poster: string
  summary: string
  chapters: {
    code: string
    title: string
    sub: string
    startSec: number
    endSec: number
  }[]
}

export const DEMO_VIDEOS: DemoVideoOption[] = [
  {
    id: "showcase",
    label: "Ultimate Showcase + Live HUD",
    badge: "1080p · 30 fps · AAC",
    src: "./media/videos/ultimate-demo-showcase.mp4",
    poster: "./media/photos/hero-3q-front.png",
    summary: "Handheld floor footage synchronized with live autocar OpenCV perception, Bird-View lane fit, and Behavior Tree telemetry.",
    chapters: [
      { code: "01", title: "Blockbar Wait & Launch", sub: "Clause 3.4.3 · Holds behind closed gate", startSec: 0.0, endSec: 4.8 },
      { code: "02", title: "Crosswalk Red → Green", sub: "Clause 3.4.1 · Latched stop until green", startSec: 4.8, endSec: 8.6 },
      { code: "03", title: "Sudden LEGO Pedestrian", sub: "Clause 3.4.2 · <20 cm emergency stop", startSec: 8.6, endSec: 14.3 },
    ],
  },
  {
    id: "phone",
    label: "Raw Handheld Phone Cut",
    badge: "1080p · Zero Overlays",
    src: "./media/videos/ultimate-demo-phone.mp4",
    poster: "./media/missions/mission-01-barrier.png",
    summary: "Pure continuous smartphone cut with original N20 gearmotor & SG90 servo acoustics and zero graphic overlays.",
    chapters: [
      { code: "01", title: "Blockbar Gate Lift", sub: "SG90 servo raise & smooth launch", startSec: 0.0, endSec: 4.8 },
      { code: "02", title: "Crosswalk Signal Release", sub: "Clean stop before zebra stripes", startSec: 4.8, endSec: 8.6 },
      { code: "03", title: "LEGO Obstacle Halt", sub: "Immediate coast & resume on clear", startSec: 8.6, endSec: 14.3 },
    ],
  },
  {
    id: "sim",
    label: "60 FPS OpenCV Simulator",
    badge: "60 fps · All 4 Missions",
    src: "./media/videos/simulator-full-mission.mp4",
    poster: "./media/cad/viewport.png",
    summary: "Deterministic 33.8-second full-mission simulation exercising Blockbar, 15 cm Gap Hold, Traffic Light, and Sudden Pedestrian.",
    chapters: [
      { code: "01", title: "Start Blockbar Hold", sub: "Barrier wait → open at T+2.4s", startSec: 0.0, endSec: 4.5 },
      { code: "02", title: "15 cm Lane Gap Hold", sub: "Missing lane hold → reacquire", startSec: 4.5, endSec: 6.9 },
      { code: "03", title: "Red Light + Crosswalk", sub: "Emergency stop → green release", startSec: 6.9, endSec: 16.5 },
      { code: "04", title: "Curve + Pedestrian", sub: "90° curve & <20 cm sudden stop", startSec: 16.5, endSec: 33.8 },
    ],
  },
]

export type GalleryCategory = "all" | "missions" | "hardware" | "cad"

export interface GalleryItem {
  code: string
  category: Exclude<GalleryCategory, "all">
  tag: string
  title: string
  description: string
  metric: string
  src: string
  contain?: boolean
}

export const GALLERY_ITEMS: GalleryItem[] = [
  {
    code: "#01",
    category: "missions",
    tag: "Clause 3.4.3 / 5.2",
    title: "Start Blockbar Recognition",
    description: "Asymmetric Top/Bottom ROI catches the 2.5 cm high striped barrier gate at start, holding zero PWM until three clear open observations.",
    metric: "20 cm bar · 2.5 cm H",
    src: "./media/missions/mission-01-barrier.png",
  },
  {
    code: "#02",
    category: "missions",
    tag: "Clause 3.4.1 / 5.1.3.1",
    title: "Crosswalk Red Light Latch",
    description: "Dual-band HSV red detection immediately triggers coasting Emergency Stop ahead of the white zebra crosswalk.",
    metric: "8 cm RGB lamp · 0 overlap",
    src: "./media/missions/mission-02-traffic-light.png",
  },
  {
    code: "#03",
    category: "missions",
    tag: "Clause 3.4.1",
    title: "Green Signal Release",
    description: "Red remains strictly latched until verified green signal clears the state, smoothly accelerating while ignoring broad crosswalk stripes.",
    metric: "Deterministic latch release",
    src: "./media/missions/mission-02b-traffic-light-green.png",
  },
  {
    code: "#04",
    category: "missions",
    tag: "Clause 3.4.2 / 5.1.3.3",
    title: "Sudden LEGO Pedestrian Stop",
    description: "Within the <20 cm proximity gate, contour classification halts the vehicle cleanly in front of the 4.5 cm LEGO figure without contact.",
    metric: "3-frame clear confirmation",
    src: "./media/missions/mission-03-pedestrian.png",
  },
  {
    code: "#05",
    category: "missions",
    tag: "Clause 3.3.3 / 5.1.3.6",
    title: "15 cm Lane Discontinuity & Curve",
    description: "MissingLaneHold preserves linear and angular velocity across unmarked black gaps up to 1.6 s while rejecting partial edge noise.",
    metric: "15–20 cm gap · 20 cm lane",
    src: "./media/missions/mission-04-gap-curve.png",
  },
  {
    code: "#06",
    category: "hardware",
    tag: "Chassis v009 / v010",
    title: "Two-Tier PETG Assembly",
    description: "Compact 149 × 176 × 116.7 mm vehicle with 4 mm decks, 35 mm M3 spacers, 3S 18650 battery bay, and recessed underside zip-tie channels.",
    metric: "621.5 g est · 8 mm clear",
    src: "./media/photos/hero-3q-front.png",
  },
  {
    code: "#07",
    category: "hardware",
    tag: "Elevation & Pitch",
    title: "Side Profile & Ground Clearance",
    description: "8.0 mm nominal non-wheel ground clearance handles IROC's 2° slope and 3 mm gap tolerance while setting camera pitch to 25° down.",
    metric: "130 mm track · 43 mm tires",
    src: "./media/photos/studio-side.png",
  },
  {
    code: "#08",
    category: "hardware",
    tag: "Upper Deck Layout",
    title: "Top-Down Electronics Packaging",
    description: "Clean service access to Raspberry Pi 5 active cooler, IMX219 FPC ribbon, M2-clamped TB6612FNG breakout, and elevated XL4015 buck.",
    metric: "34 routed wire segments",
    src: "./media/photos/studio-top.png",
    contain: true,
  },
  {
    code: "#09",
    category: "hardware",
    tag: "Macro Harness",
    title: "IMX219 Pivot & TB6612 Retainer",
    description: "Horizontal M3×45 camera hinge paired with an edge-clamping M2 driver retainer that leaves all 16 vertical header pins clear.",
    metric: "120° diag FOV · M2/M3",
    src: "./media/photos/closeup-camera-pi.png",
  },
  {
    code: "#10",
    category: "cad",
    tag: "OpenSCAD v009",
    title: "Exploded Printable Architecture",
    description: "8 oriented watertight STL groups yielding 11 physical PETG pieces plus 3 pre-print fit coupons (motor base, motor cap, battery gauge).",
    metric: "35/35 digital CAD checks",
    src: "./media/cad/exploded.png",
    contain: true,
  },
  {
    code: "#11",
    category: "cad",
    tag: "Harness Validation",
    title: "34-Segment Wire Routing Preview",
    description: "Every power trunk, motor branch, star splice, inline switch, and FPC camera ribbon checked for clearance against tires, decks, and cooler.",
    metric: "0 collisions > 0.45 mm",
    src: "./media/cad/wiring.png",
    contain: true,
  },
  {
    code: "#12",
    category: "cad",
    tag: "Vision & Control",
    title: "Real-Time OpenCV Diagnostic Lab",
    description: "Metric 3×3 m arena projection, asymmetric signal/road ROI split, rectified bird-view lane-center fit, behavior tree selector, and live PWM.",
    metric: "332 FPS · p95 3.29 ms",
    src: "./media/cad/viewport.png",
  },
]

export const IROC_COMPLIANCE = [
  { clause: "2.2.1.1", requirement: "Robot envelope ≤ 180 × 200 × 250 mm", solution: "149 × 176 × 116.73 mm (under 180 mm on every axis)", status: "PASS" },
  { clause: "2.2.3.1", requirement: "Primary control via onboard camera", solution: "Waveshare IMX219-120 (25° pitch, Picamera2 RGB888)", status: "PASS" },
  { clause: "2.2.5.1", requirement: "Independent onboard power source", solution: "3S 18650 pack (11.1 V nom / 12.6 V max) + XL4015 5.1 V", status: "PASS" },
  { clause: "3.2.1", requirement: "2° slope & 3 mm arena gap tolerance", solution: "8.0 mm ground clearance, recessed underside ties/heads", status: "PASS" },
  { clause: "3.3.2–3.3.4", requirement: "2 cm white lines, 20 cm lane, 15–20 cm gap", solution: "Bird-view quadratic lane fit + MissingLaneHold (1.6 s cap)", status: "PASS" },
  { clause: "3.4.1 / 5.1.3", requirement: "8 cm RGB traffic light before crosswalk", solution: "Dual-band HSV red latch → green release, broad stripe filter", status: "PASS" },
  { clause: "3.4.2 / 3.4.3", requirement: "Sudden pedestrian (~4.5 cm) & 2.5 cm blockbar", solution: "<20 cm gated classifier → EmergencyStop / BarrierWait", status: "PASS" },
]

export const BOM_ROWS = [
  { subsystem: "Compute", part: "Raspberry Pi 5 + Active Cooler", qty: "1", spec: "Onboard OpenCV perception & lgpio 10 kHz PWM" },
  { subsystem: "Vision", part: "Waveshare IMX219-120 CSI Camera", qty: "1", spec: "120° diag FOV, 25° pitch down, 22-to-15 pin FPC" },
  { subsystem: "Motor Driver", part: "TB6612FNG Breakout (holeless)", qty: "1 (+1 spare)", spec: "Ch A left pair / Ch B right pair, 50% duty ceiling" },
  { subsystem: "Power Buck", part: "XL4015 CC/CV Buck Converter", qty: "1", spec: "Tuned to 5.0–5.1 V on 4× 8 mm M3 spacers" },
  { subsystem: "Battery", part: "3S 18650 Pack + Inline Rocker Switch", qty: "1", spec: "11.1 V nom / 12.6 V full, 3 Ah, 2× 300 mm zip ties" },
  { subsystem: "Drivetrain", part: "GA12 / N20 6 V Gearmotors + K346 Tires", qty: "4", spec: "43 × 19 mm treaded tires, cradles + M3 caps + ties" },
  { subsystem: "Structure", part: "3D-Printed PETG Chassis (v009/v010)", qty: "8 STLs (11 pcs)", spec: "4 mm decks, 5 walls, 35% gyroid infill, 0.20 mm layers" },
  { subsystem: "Fasteners", part: "M3 / M2.5 / M2 Hardware & Spacers", qty: "43 / 27 / 10 / 8", spec: "4× 35 mm nylon deck spacers, 4× 8 mm buck spacers" },
]

export const GPIO_ROWS = [
  { signal: "AIN1 / AIN2 / PWMA", bcm: "GPIO 5 / 6 / 12", pin: "29 / 31 / 32", role: "Left motor pair (FL + RL parallel, 10 kHz PWM)" },
  { signal: "BIN1 / BIN2 / PWMB", bcm: "GPIO 21 / 26 / 13", pin: "40 / 37 / 33", role: "Right motor pair (FR + RR mirrored, 10 kHz PWM)" },
  { signal: "STBY", bcm: "GPIO 22", pin: "15", role: "Shared driver standby (LOW = immediate coast)" },
  { signal: "5.1 V / GND / 3.3 V", bcm: "Power rails", pin: "2,4 / 6,9 / 1", role: "XL4015 → Pi 5 power; Pi 3.3 V → TB6612 VCC" },
  { signal: "TRIG / ECHO (opt.)", bcm: "GPIO 23 / 24", pin: "16 / 18", role: "Optional HC-SR04 proximity gate (<20 cm)" },
]
