---
version: alpha
name: Vehicle control lab
description: A native instrument viewport organized around measured motion and camera evidence.
colors:
  background: "#E2EAEF"
  ink: "#1D2833"
  muted: "#495B6E"
  accent: "#2060AB"
  danger: "#C03236"
  panel: "#F4F8FA"
  rule: "#B0BEC9"
  path: "#43A1D1"
typography:
  sans:
    fontFamily: OpenCV Hershey Simplex
  data:
    fontFamily: OpenCV Hershey Simplex
rounded:
  DEFAULT: "0px"
spacing:
  outer: "24px"
  panel-gap: "32px"
components:
  viewport:
    width: "1160px"
    height: "820px"
  button:
    height: "27px"
---

# Vehicle control lab

The reference is a robotics bench instrument: the black arena is the dominant
surface, with camera and extracted boundary evidence alongside it. Pale steel
chrome separates controls from measured imagery. The camera footprint on the
arena is the signature element and represents the actual calibrated projection.
There is no marketing content, decorative motion, or network content.

`autocar/view.py:PALETTE` is the canonical runtime token owner. Frontmatter mirrors
its BGR tuples as hexadecimal RGB. Typography uses OpenCV's built-in glyphs so
rendering needs no downloaded fonts. Title, panel labels, state labels, and numeric
measurements have distinct scales. English is the only diagnostic locale.

The one native viewport uses a fixed 1160 x 820 composition. Arena, camera, bird
view, active tree node, and PWM remain in stable positions. Labels and an active
arrow accompany color. Pause and quit work with the keyboard and pointer;
mission toggles and reset operate in simulation only. All shortcuts remain visible.
The track image is black by field requirement, independent of the pale UI theme.

No browser controls, forms, lists, overlays, scrollbars, or multi-screen workflows
exist. The native OpenCV canvas does not expose screen-reader semantics; headless
telemetry is the text alternative. Small displays should use OS scaling or headless
mode; a responsive web UI and full screen-reader interaction are not claimed.
