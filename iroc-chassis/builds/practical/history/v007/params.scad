// ==========================================
// Prototype Hardware and Fit Parameters
// ==========================================
// Intentional practical-prototype revision, 2026-11-23.
// Motor/wheel/camera nominal values retained; Pi 5 drawing used for revision 2. Photo-based pack/converter
// values are conservative fit hypotheses, NOT verified manufacturer dimensions.
// Checksum records this revision; fit samples must establish final dimensions.

$fn = 64;                       // Smooth cylinder rendering
tolerance = 0.3;                // 3D printer expansion allowance (mm)

// --- Chassis Bounds & Constraints ---
max_length = 180.0;             // Max vehicle length (mm)
max_width = 180.0;              // Conservative all-axis cap; official 18 x 20 x 25 cm has unlabeled axes
max_height = 180.0;             // Max vehicle height (mm)
plate_h = 4.0;                  // Plate thickness (mm)
standoff_h = 35.0;              // Vertical distance between plates (mm)
corner_r = 8.0;                 // Plate corner fillet radius (mm)

// --- GA12-N20 Mini Metal Gearmotors (4x) ---
n20_width = 12.0 + tolerance;   // Gearbox width (mm)
n20_thickness = 10.0 + tolerance; // Flat-side thickness (mm)
n20_height = 26.0 + tolerance;  // Total motor body length, excluding shaft (mm)
n20_shaft_d = 3.0;              // D-shaft diameter (mm)
n20_shaft_len = 9.3;            // D-shaft length (mm)

// --- K346 Rubber Wheels (4x) ---
wheel_d = 43.0;                 // Outer tire diameter (mm)
wheel_w = 19.0;                 // Tire tread width (mm)
wheel_bore_d = 3.0;             // D-shaft center bore (mm)

// --- One holeless TB6612FNG breakout (second purchased board is spare) ---
tb6612_w = 20.32;               // PCB width (mm)
tb6612_l = 20.32;               // PCB length (mm)
tb6612_hole_d = 0;// Actual board has no mounting holes
tb6612_hole_pitch = 0;      // Hole spacing (mm)

// --- Photographed CC/CV buck variant: envelope and pitches need physical fitting ---
// Carrier has adjustable slots; pitches below are STARTING positions only.
xl4015_w = 50.0;                // PCB width (mm)
xl4015_l = 70.0;                // PCB length (mm)
xl4015_hole_d = 3.0 + tolerance;// M3 mounting hole diameter
xl4015_hole_x = 60.0;           // Pitch along length (mm)
xl4015_hole_y = 40.0;           // Pitch along width (mm)

// --- Sony IMX219-120 Camera Module (1x) ---
imx219_w = 25.0;                // PCB width (mm)
imx219_l = 24.0;                // PCB length (mm)
imx219_hole_d = 2.0 + tolerance;// M2 mounting hole diameter
imx219_hole_x = 21.0;           // Horizontal hole spacing (mm)
imx219_hole_y = 12.5;           // Vertical hole spacing (mm)
imx219_lens_depth = 18.0;       // Wide 120 degree lens protrusion (mm)

// --- Raspberry Pi 5 (1x) ---
pi5_w = 56.0;                   // PCB width (mm)
pi5_l = 85.0;                   // PCB length (mm)
pi5_hole_d = 2.8 + tolerance;   // M2.5 mounting hole diameter
pi5_hole_x = 49.0;              // Hole spacing width (mm)
pi5_hole_y = 58.0;              // Hole spacing length (mm)
pi5_boss_h = 6.0;               // Printed standoff boss height (mm)

// --- Photographed 18650 holder: candidate clearance envelope, not cell chemistry/configuration ---
bat_w = 80.0;                   // Fore/aft clearance envelope (mm)
bat_l = 95.0;                   // Transverse clearance envelope (mm)
bat_h = 25.0;                   // Clearance height (mm)
bat_strap_w = 3.0;             // Battery zip tie width (mm)
bat_strap_h = 0.8;  // Battery tie nominal thickness (mm)
