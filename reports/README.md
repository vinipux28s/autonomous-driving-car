# Verification evidence

## Pi 5 / single-driver controller — 2026-11-24

`pi5-verification.json` records the capped controller's seven passing acceptance
cases on Linux x86-64, Python 3.12.16, OpenCV 4.14.0. The 160-second course
covered 25.597 m with four gap reacquisitions and 7.55 mm maximum center offset.
All wheel contact points stayed inside. The 15 cm gap retained a constant,
nonzero drive command for 74 ticks. Light, barrier and pedestrian stop/recovery
checks passed. Render capacity was 260.1 FPS, p95 4.297 ms versus 16.667 ms.
This measures viewport composition, not OS window presentation or Pi throughput.

`pi5-tests.txt` records **31 passing tests**, including the new two-channel map,
explicit lgpio factory, hard 50% ceiling, startup/deceleration ramps, reversal
neutral interval, immediate coast, command watchdog, stale-command recovery,
allocation failure, worker failure, and concurrent shutdown. Motion timing tests
use a deterministic clock; GPIO tests use doubles. No Pi or live motors were
connected. The software PWM backend is deliberately limited to 10 kHz by lgpio;
15–20 kHz and real current/thermal/stall validation are not claimed.

Default simulation geometry is retained for historical comparisons. The
updated physical example separately uses 43 mm wheels and a 130 mm track;
its RPM and camera inputs remain unmeasured. The simulator enforces the command
cap but does not simulate the hardware adapter's ramp/reversal dynamics.

## Gap behavior regression — 2026-10-21

Windows 11, Python 3.14.0, OpenCV 4.14.0. `gap-fix-verification.json` contains
the latest full run. The original controller first departed at frame 3009
(50.17 simulated seconds), just beyond the previous 50-second acceptance run.
Partial markings near the gap caused an extrapolated steering correction which
the missing-lane node then held.

| Check | Result |
| --- | --- |
| Unittest suite | 16 tests passed, including second-lap and weak/flashing-lane regressions |
| Default 20 cm-gap course | 160 seconds, 25.6008 m, four reacquisitions, all wheel contact points inside |
| Maximum default-course center offset | 7.55 mm |
| 15 cm gap | 74 constant, nonzero hold ticks; lane reacquired |
| Red / barrier / pedestrian | All stop, hold, and recovery checks passed |
| Render benchmark | **Failed**: 32.7 FPS mean capacity, 39.254 ms p95 against 16.667 ms budget |

Another simulator window was running during this measurement; concurrent load
was not isolated. The full verification command therefore exited with status 1
despite all six navigation/mission cases passing. The new lane fit requires
enough forward support and confidence, and recovery requires three consecutive
reliable frames. Restart an already-running simulator to load the correction.

## Initial implementation — 2026-10-18

Measured on 2026-10-18 on Windows 11, Python 3.14.0, OpenCV 4.13.0.
These are development-host results; Raspberry Pi execution was not measured.

| Check | Result |
| --- | --- |
| `python -m unittest discover -s tests -v` | 13 tests passed |
| `python -m autocar --verify` | All seven acceptance / throughput cases passed |
| Uninterrupted circuit | 8.0003 m; maximum center offset 7.49 mm; wheel contact points inside lane throughout |
| Default circuit with 20 cm gap | 8.0002 m; maximum center offset 17.09 mm; wheel contact points inside throughout |
| 15 cm gap | 39 hold ticks; unchanged nonzero drive tuple; lane reacquired |
| Red / barrier / pedestrian | Stop, remain stationary, and resume after clearance |
| 300-frame composition benchmark | 94.0 FPS mean capacity; 12.932 ms p95 versus 16.667 ms budget |
| Native window interactions | 158 presented frames at 59.99 FPS, including pause/resume, light, barrier, reset, quit |
| Editable package build/install | Passed |
| Python compile check | Passed |

`verification.json` contains the full acceptance report. `native-interaction.json`
records the native window check, performed by sending keyboard messages to the
actual OpenCV window and observing its PWM stream. GPIO tests use fake pins;
they verify command polarity, duty cycles, watchdog behavior, and cleanup without
claiming electrical validation. The benchmark includes warmup and excludes OS
presentation; the native check measures presentation separately.
