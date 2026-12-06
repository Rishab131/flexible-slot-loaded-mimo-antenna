# PCB layout derivatives

- [Single-element board](single-element/single-element.kicad_pcb) · [Geometry and checks](single-element/)
- [Connected-ground four-port board](four-port/four-port-flex.kicad_pcb) · [Geometry and checks](four-port/)

Both layouts preserve separate top radiator copper and bottom ground copper. The 0.8 mm thickness and Melinex PET are **HFSS modeling inputs**, not a flex house stack-up specification. Treat the exported artwork as geometry for review. There is no verified connector footprint, probe or cable launch, coverlay design, bend qualification, or vendor fabrication stack-up.

## Before ordering

1. Compare the loaded board to the original AEDT geometry and confirm the opposite-side orientation and feed locations. Do not map PCB compass labels to the archived S-parameter port numbers without checking the HFSS ports.
2. Confirm the available dielectric, copper thickness, coverlay openings, minimum feature sizes, and board outline tolerances with the selected fabrication process.
3. Design the actual feed launches, then re-simulate using the final process stack-up. For the four-port array, assign and validate all ports and terminations before comparing to the archived traces.
4. Generate the final fabrication outputs from the revised and validated design and plan a calibrated measurement. The included simulation exports do not verify a manufactured or bent board.
