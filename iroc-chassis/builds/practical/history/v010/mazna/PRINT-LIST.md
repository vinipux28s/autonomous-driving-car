# v010 production printing list

All eight required production STL files are present. Print eleven physical pieces:

| File | Quantity |
| --- | ---: |
| bottom_plate.stl | 1 |
| top_plate.stl | 1 |
| motor_cap.stl | **4** |
| buck_carrier.stl | 1 |
| driver_carrier.stl | 1 |
| driver_retainer.stl | 1 |
| camera_mast.stl | 1 |
| camera_carrier.stl | 1 |

`motor_cap.stl` is the single production cap, copied from the validated,
print-oriented `motor_fit_cap.stl`. It is already roof-down on Z=0.
Do not also print the four-cap set `motor_caps.stl`.

The other seven files retain the original v010 assembly coordinates. In the
slicer, place their flat printing faces on the bed and translate to Z=0:

- Bottom/top plates and both electronics carriers/driver retainer: flat undersides down.
- Camera mast: rotate 90 degrees about X to lay its broad rear face down.
- Camera carrier: rotate 115 degrees about X to lay its back down, undoing the assembly tilt.
- Inspect supports at the camera feet/pivot and verify every part rests on the bed.

All parts fit individually on a 256 x 256 mm bed in these orientations.
The motor fit base and battery gauge are test coupons, not production parts;
they are available in the parent v010 folder. Physical fit/load tests remain pending.
