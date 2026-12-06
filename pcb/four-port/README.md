# Four-port flexible antenna PCB

[Open the editable KiCad board](four-port-flex.kicad_pcb) in KiCad PCB Editor 10. The board is a two-layer, **56 × 56 mm** geometry translation of the supplied HFSS **MIMO** design. It preserves the four rotated front-side radiators and the one connected, slotted reverse ground. The board thickness field is **0.8 mm**, matching the simulated Melinex PET substrate thickness; it is not a manufacturer stackup specification.

| Front copper | Reverse copper, viewed through the board from the front |
| --- | --- |
| ![Four separate front copper radiators with edge feeds](front-preview.svg) | ![Connected slotted reverse ground in the same coordinate frame](back-preview.svg) |

## Geometry provenance

The [generator](build_four_port.py) reads the planar triangles from the supplied `models/hfss/Project13.aedtresults/mf_1/GeometryCache/BodyCache` files, removes shared interior triangle edges, and writes the remaining contours as editable filled copper graphics. It does not trace a screenshot or reconstruct the curved apertures from approximate manuscript dimensions. Arc outlines retain the original HFSS cache's faceting; consult the HFSS solid model if analytic curve geometry is needed. The source HFSS thickness-direction excitation sheets and the surrounding air box are not copper and were not converted.

The four **1.25 mm** edge strips terminate at these locations in the board drawing, measured right and down from the upper-left corner:

| Edge | Centre location (mm) |
| --- | --- |
| Left | (0, 10) |
| Top | (46, 0) |
| Right | (56, 46) |
| Bottom | (10, 56) |

These are positional labels, not assignments to the archived S-parameter port numbers. The layout contains no vias, drill holes, components, or connector footprints.

## Checks and fabrication limits

- Reopening the native board in KiCad confirmed a 56 × 56 mm outline, 0.8 mm thickness, four front-side copper shapes, and one reverse-side copper shape. Each front shape has one aperture and an area of 361.604245 mm²; the reverse shape has five openings and an area of 666 mm². The source facet areas agree with the reloaded board areas to within 0.0001 mm².
- KiCad 10.0.8 generated the two SVG reviews and successfully plotted both copper layers and the outline to test Gerber files. The SVGs are inspection images, not artwork to fabricate from. Test plots are not included.
- Default KiCad DRC reported five copper-to-outline violations (each front shape and the connected reverse ground). This artwork intentionally retains source copper at the substrate edge. The warnings are not suppressed. No other DRC violations were reported by this check.
- This is a **layout for review**, not a fabrication release. Copper thickness, PET process, finish, coverlay, edge clearance and a physical RF launch must be selected and validated for the intended process. Any fabrication changes, particularly around the feed, require a fresh electromagnetic check. The published simulation plots do not validate the KiCad layout as built hardware.

To regenerate with a Python interpreter that has KiCad's `pcbnew` installed:

```sh
python build_four_port.py
```
