# Google Flow (Veo 3.1) Handheld Phone Demo Kit

Tuned for **Google Flow** — works when attaching the shot's Start Frame alongside extra hardware reference photos (`hero-3q-front.png`, `studio-side.png`, `studio-top.png`, `closeup-camera-pi.png`). Each prompt explicitly names which file is the **Start Frame** and marks all other attached images as **reference-only**.

---

## Quick Setup in Google Flow

1. In **Agent settings**:
   - **Confirm before generating:** `Always`
   - **Video defaults:** `Veo 3.1 - Quality`, `16:9`, `1 output`
   - **Memory (`+ Add new`):** Paste:
     > The robot car is a compact 2-tier matte-gray 3D-printed chassis with 4 black treaded wheels, a navy-blue 3S battery strapped underneath, a green Raspberry Pi 5 with silver USB/Ethernet ports and tilted black IMX219 camera lens at the FRONT, a red driver board with rainbow jumper wires on the right side, and a green buck converter at the REAR. The camera/USB end is ALWAYS the FRONT moving forward — never reverse or orbit behind the car. All videos are candid handheld smartphone recordings on a homemade matte-black corrugated cardboard track with 2 cm white electrical-tape lane lines on a light wood laminate floor. Never duplicate barriers or traffic lights.
2. Upload the optional car reference photos once into your project (`docs/showcase/photos/hero-3q-front.png`, `studio-side.png`, `studio-top.png`, `closeup-camera-pi.png`), then for each shot below attach its **Start Frame** from `docs/showcase/i2v-kit/frames/` and paste the prompt verbatim.
3. Download the 4 clips into `docs/showcase/i2v-kit/clips/` as `clip_01.mp4` .. `clip_04.mp4`, then run:
   ```bash
   .venv/bin/python scripts/assemble_i2v_demo.py
   ```
   Outputs (preserving original realistic motor & servo audio with smooth crossfades):
   - `docs/showcase/videos/ultimate-demo-phone.mp4` — Raw handheld phone cut (zero overlays)
   - `docs/showcase/videos/ultimate-demo-showcase.mp4` — Handheld cut + synced corner `autocar` OpenCV HUD
   - `docs/showcase/videos/ultimate-demo-preview.gif` — Updated 720p README loop

---

## Shot-by-Shot Prompts (Attach Image + Paste into Flow)

### Shot 1 — `clip_01.mp4`: Blockbar Wait, Gate Lift & Smooth Launch (8 s)
- **Start Frame:** `docs/showcase/i2v-kit/frames/01_barrier_start.png`
- **Optional Reference-Only Photos:** `docs/showcase/photos/hero-3q-front.png`, `studio-side.png`, `studio-top.png`
- **Prompt:**
  > Generate an 8-second Veo 3.1 Quality 16:9 video in Frames-to-Video mode. Use `01_barrier_start.png` (`docs/showcase/i2v-kit/frames/01_barrier_start.png`) as the EXACT Start Frame (first frame of the video — preserve its exact initial camera angle, room, cardboard track, and single barrier). Any other attached photos (`hero-3q-front.png`, `studio-side.png`, `studio-top.png`, `closeup-camera-pi.png`) are ONLY visual references for the robot car's hardware details and must NOT be used as the start frame or background. Keep this exact knee-height handheld smartphone front-right 3/4 viewpoint — NEVER orbit behind the car. The end of the robot with the tilted black camera lens and silver Raspberry Pi USB ports is the FRONT facing bottom-right; the green converter board is the REAR. The robot starts completely stopped and silent behind the SINGLE closed orange-and-white striped cardboard barrier gate. Hold completely motionless for 1.5 seconds. At 1.5 seconds, the blue micro servo buzzes softly and swings the striped barrier arm 90 degrees straight upward to vertical (open). After a 0.6-second pause, the small N20 gearmotors whirr gently and the robot drives smoothly FORWARD toward the bottom-right, passing cleanly under the raised arm while staying perfectly centered between the two white electrical-tape lane lines as the handheld phone pans gently right to follow it down the completely clear, empty black cardboard lane. STRICT: Only ONE barrier gate exists on the entire track — NO second barrier ahead or behind, car NEVER moves backward, natural handheld smartphone shake and real motor/servo audio only, no music, no text.

---

### Shot 2 — `clip_02.mp4`: Wide Gentle Curve & 15 cm Gap (Realistic Differential-Drive Rolling Turn)
> **Why tight 90° turns look fake in AI video:** A sharp 90° corner forces the robot to rotate its unseen rear toward the camera (causing morphed USB ports on the back) and triggers sideways skidding or fake Ackermann front-wheel steering. A **wide, gentle sweeping curve (~35°–45°)** keeps the robot in a natural 3/4 view while its 4 fixed parallel wheels roll smoothly forward in a true differential-drive arc.

- **Step 2A — Generate Gentle-Curve Start Frame (Nano Banana 3 Image in Google Flow):**
  - **Attach as references:** `docs/showcase/i2v-kit/frames/04_pedestrian_clean_start.png` (locks exact car, wide 20 cm lane width, and wood floor) + `docs/showcase/photos/hero-3q-front.png`
  - **Image Prompt:**
    > Candid elevated 3/4 indoor smartphone photograph on a light beige wood-grain laminate floor showing this exact 3D-printed autonomous robot car (matching `04_pedestrian_clean_start.png` and `hero-3q-front.png`) on a WIDE homemade matte-black corrugated cardboard IROC track. **EXACT COMPOSITION:** Place the robot car in the **LOWER-LEFT** of the frame inside the wide lane, facing toward the **RIGHT** (tilted black IMX219 camera lens and silver Raspberry Pi USB ports at the FRONT pointing right). Directly in front of the robot is a clean **15 cm unmarked black gap** where both white electrical-tape boundary lines stop cleanly. Immediately after the gap, both white tape lines resume and sweep across the middle and right side of the frame in a **VERY WIDE, GENTLE, LONG sweeping curve (~35 to 45 degrees gently bending toward the upper-right — NOT a tight or sharp 90-degree corner)**. CRITICAL PROPORTIONS: The two parallel 2 cm white tape lines are clearly WIDER than the robot's wheels (20 cm lane vs 15 cm car width) with generous matte-black cardboard margin outside both left and right tires along the entire track. All four black wheels are mounted strictly straight and parallel to the chassis (fixed-axle 4WD). Warm natural indoor lighting, authentic shadows, zero hands, zero obstacles, no text or watermarks.
- **Step 2B — Animate Smooth Differential-Drive Arc (`clip_02.mp4`, Veo 3.1 Quality 8 s):**
  - **Start Frame:** The newly generated wide gentle-curve image from Step 2A (verify: no hands, wide lane wider than the wheels, gentle long curve ahead on the right!)
  - **Video Prompt:**
    > Generate an 8-second Veo 3.1 Quality 16:9 video in Frames-to-Video mode using the gentle-curve image from Step 2A as the EXACT Start Frame. Handheld smartphone camera pans smoothly to the right keeping pace alongside the robot at the same elevated front-right 3/4 angle so the robot never turns its back to the camera. **STRICT VEHICLE PHYSICS (FIXED-AXLE 4WD DIFFERENTIAL DRIVE):** All four black rubber wheels remain rigidly straight and parallel to the chassis at all times — the front wheels NEVER pivot sideways like a car steering rack. With a steady, realistic N20 electric gearmotor whirr, the robot drives smoothly FORWARD at a steady, modest pace: first rolling straight across the 15 cm unmarked black gap without swerving, then smoothly following the wide gentle curve toward the upper-right in one continuous natural rolling arc (outer wheels rolling slightly faster than inner wheels), keeping all four tires comfortably inside the two white tape lines with ZERO sideways skidding, ZERO crab-walking, ZERO stopping, and ZERO reversing. Keep the exact hardware geometry identical from start to finish (no morphing, no extra ports on the rear). Natural indoor lighting, realistic gentle handheld smartphone tracking pan, real motor hum audio only, no music, no text.

---

### Shot 3 — `clip_03.mp4`: Crosswalk Stop on RED Light → Resume on GREEN (8 s)
- **Start Frame:** `docs/showcase/i2v-kit/frames/03a_red_light_start.png`
- **Optional Reference-Only Photos:** `docs/showcase/i2v-kit/frames/03b_green_light_end.png` (green LED color reference), `docs/showcase/photos/hero-3q-front.png`, `studio-side.png`
- **Prompt:**
  > Generate an 8-second Veo 3.1 Quality 16:9 video in Frames-to-Video mode. Use `03a_red_light_start.png` (`docs/showcase/i2v-kit/frames/03a_red_light_start.png`) as the EXACT Start Frame (first frame of the video — keep its exact camera angle, robot car, zebra crosswalk, single LED stand, and room). Leave End Frame empty so the robot drives fully across the crosswalk; any other attached photos (`03b_green_light_end.png`, `hero-3q-front.png`, `studio-side.png`, `studio-top.png`) are ONLY visual references (for the green LED glow and car hardware details) and must NOT replace the start frame. Hold this front-right 3/4 handheld smartphone angle with subtle natural breathing — NEVER orbit behind the car. The end with the tilted black camera lens and silver Raspberry Pi USB ports is the FRONT facing bottom-right. The robot starts completely stopped and silent on the black cardboard track right at the edge of the white tape zebra crosswalk while the SINGLE miniature 3x3 cm DIY RGB LED module on the thin stand glows bright RED, casting a soft red glow on the black cardboard. The robot stays completely motionless for 2.5 seconds. At 2.5 seconds, that same single RGB LED switches instantaneously from bright RED to bright GREEN (matching the green glow in `03b_green_light_end.png`), casting a soft green glow on the black cardboard and front chassis. At 3.0 seconds, the N20 gearmotors whirr gently and the robot accelerates smoothly FORWARD toward the bottom-right, driving steadily across the white zebra crosswalk stripes and continuing down the open black lane between the two white tape lines as the handheld phone pans gently right to follow it. STRICT: Only ONE traffic light exists, no extra lights or barriers appear, car moves strictly forward, natural quiet room audio transitioning to soft gearmotor whirr, no music, no text.

---

### Shot 4 — `clip_04.mp4`: Sudden Mission — LEGO Minifigure Emergency Stop & Resume (8 s)
- **Start Frame:** `docs/showcase/i2v-kit/frames/04_pedestrian_clean_start.png`
- **Optional Reference-Only Photos:** `docs/showcase/photos/hero-3q-front.png`, `studio-side.png`, `studio-top.png`
- **Prompt:**
  > Generate an 8-second Veo 3.1 Quality 16:9 video in Frames-to-Video mode. Use `04_pedestrian_clean_start.png` (`docs/showcase/i2v-kit/frames/04_pedestrian_clean_start.png`) as the EXACT Start Frame (first frame of the video — exact same 3D-printed v009 robot car on the empty straight matte-black cardboard lane on the light wood laminate floor). Any other attached photos (`hero-3q-front.png`, `studio-side.png`, `studio-top.png`, `closeup-camera-pi.png`) are ONLY visual references for the robot car's hardware details and must NOT be used as the start frame or background. Keep this exact front-right 3/4 handheld smartphone angle — NEVER orbit behind the car. The end with the tilted black camera lens and silver Raspberry Pi USB ports is the FRONT facing bottom-right. From 0.0 to 1.4 seconds, the robot rolls slowly and smoothly FORWARD toward the bottom-right down the empty white-taped lane with a soft N20 gearmotor whirr. At 1.4 seconds, a real human hand reaches briefly in from the right edge of the frame and places a small glossy 4.5 cm LEGO minifigure (bright blue torso/legs and classic yellow head) standing upright in the center of the black lane about 18 cm ahead of the robot, then pulls cleanly out of frame. As the robot approaches within 12 cm of the LEGO minifigure at 2.5 seconds, it performs a crisp, immediate emergency stop cleanly in front of the LEGO figure without touching it — motors go completely silent. The robot waits motionless facing the LEGO figure from 2.5 to 5.2 seconds. At 5.2 seconds, the human hand reaches back in, lifts the LEGO minifigure cleanly off the track, and pulls out of frame. After a brief 0.5-second confirmation pause, the gearmotors whirr smoothly again and the robot resumes driving FORWARD toward the bottom-right centered between the two white tape lines. STRICT: No barriers or traffic lights appear, authentic warm indoor lighting, realistic shadows, natural smartphone audio only, no music, no text.
