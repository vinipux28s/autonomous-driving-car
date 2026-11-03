// ==========================================
// Verified Manufacturer Hardware Parameters
// ==========================================
// Frozen task-supplied specification; see README.md for verification scope.

$fn = 64;                       // Smooth cylinder rendering
tolerance = 0.3;                // 3D printer expansion allowance (mm)

// --- Chassis Bounds & Constraints ---
max_length = 180.0;             // Max vehicle length (mm)
max_width = 120.0;              // Max vehicle width (mm)
max_height = 140.0;             // Max vehicle height (mm)
plate_h = 3.0;                  // Plate thickness (mm)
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

// --- SAMIORE TB6612FNG Dual Motor Drivers (2x) ---
tb6612_w = 20.32;               // PCB width (mm)
tb6612_l = 20.32;               // PCB length (mm)
tb6612_hole_d = 2.0 + tolerance;// M2 mounting hole diameter
tb6612_hole_pitch = 15.24;      // Hole spacing (mm)

// --- XL4015 5A Buck Converter (1x) ---
xl4015_w = 23.5;                // PCB width (mm)
xl4015_l = 54.0;                // PCB length (mm)
xl4015_hole_d = 3.0 + tolerance;// M3 mounting hole diameter
xl4015_hole_x = 48.0;           // Pitch along length (mm)
xl4015_hole_y = 18.0;           // Pitch along width (mm)

// --- Sony IMX219-120 Camera Module (1x) ---
imx219_w = 25.0;                // PCB width (mm)
imx219_l = 24.0;                // PCB length (mm)
imx219_hole_d = 2.0 + tolerance;// M2 mounting hole diameter
imx219_hole_x = 21.0;           // Horizontal hole spacing (mm)
imx219_hole_y = 12.5;           // Vertical hole spacing (mm)
imx219_lens_depth = 18.0;       // Wide 120 degree lens protrusion (mm)

// --- Raspberry Pi 4 Model B (1x) ---
pi4_w = 56.0;                   // PCB width (mm)
pi4_l = 85.0;                   // PCB length (mm)
pi4_hole_d = 2.8 + tolerance;   // M2.5 mounting hole diameter
pi4_hole_x = 49.0;              // Hole spacing width (mm)
pi4_hole_y = 58.0;              // Hole spacing length (mm)
pi4_boss_h = 3.0;               // Printed standoff boss height (mm)

// --- 2S LiPo Battery (1x) ---
bat_w = 35.0;                   // Pack width (mm)
bat_l = 70.0;                   // Pack length (mm)
bat_h = 16.0;                   // Pack height (mm)
bat_strap_w = 20.0;             // Velcro strap slot width (mm)
bat_strap_h = 3.2 + tolerance;  // Velcro strap slot height (mm)
