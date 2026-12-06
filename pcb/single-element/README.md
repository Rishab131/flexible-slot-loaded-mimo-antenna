# Single-element antenna PCB geometry

Open [single-element.kicad_pcb](single-element.kicad_pcb) in KiCad 10. The nominal board is 20 × 30 mm, 0.8 mm thick. [Front](previews/F.Cu.svg) and [back](previews/B.Cu.svg) previews are plotted in the same front-view coordinate system. Copper shapes are editable, solid artwork rather than schematic-linked tracks or fill zones.

## Source and geometry

[The HFSS archive](../../models/hfss/Project13.aedt), design `Single element`, is the coordinate source. The generator uses substrate operation 33, the final `Slot` operation 994 at z = 0.8 mm on F.Cu, and the final `Gnd1` operation 404 at z = 0 mm on B.Cu. It replays the original planar outlines, rotations, unions and subtractions, including the trident-derived front aperture, the 1.25 mm feed and the connected T-slot in the back conductor. Circle chords deviate less than 0.00005 mm from their source circles before integer-grid rounding. KiCad placement translates the model to (60, 60) mm and reverses the Y axis for a front view.

Rebuild with `python build_single.py` using the KiCad 10 Python interpreter with `pcbnew` (commonly `/usr/bin/python3` on Linux). The generator reloads the board and verifies two copper layers, nominal thickness and preservation of copper area. The front conductor is approximately 361.468 mm² and the back conductor is 124.000 mm². The front projection also agrees closely with the archived 68-triangle body cache, which has the same extents and differs by 0.310 mm² of symmetric-difference area. The board uses the higher-resolution operation reconstruction rather than the faceted cache.

## Review, not fabrication

The [review Gerbers](review-gerbers/) contain front copper, back copper and the routed outline only. Both layers intentionally meet the board edge as in HFSS. The [DRC report](review-drc.txt) flags one copper-to-edge clearance violation on each layer under the default 0.5 mm rule; these are unresolved, not waived. The HFSS model uses ideal conducting sheets on a modeled Melinex PET dielectric. The board does not specify a qualified flex process, copper thickness, coverlay, adhesive, physical launch connector or drills. The source feed is a simulated lumped port, not a manufactured connector. Confirm the stackup and edge process with the fab and validate the physical launch with an updated EM model before manufacture. The original simulated S-parameters are not measurements and were not recomputed in KiCad.
